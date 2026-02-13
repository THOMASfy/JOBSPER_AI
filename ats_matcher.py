import re
import json
from typing import Dict, List, Tuple, Optional
from datetime import datetime
from llm import analyze_resume  # For semantic matching (if needed in future)

class ATSMatcher:
    """ATS Job Matching Score Calculator"""
    
    def __init__(self):
        # Weight configuration (should sum to 100)
        self.weights = {
            'skills': 35,
            'experience_years': 20,
            'responsibilities': 20,
            'industry': 10,
            'education_cert': 10,
            'location_travel': 5
        }
    
    def calculate_match_score(self, resume_data: Dict, job_description: str, 
                             jd_structured: Optional[Dict] = None) -> Dict:
        """
        Calculate resume-job matching score
        
        Args:
            resume_data: Parsed resume data
            job_description: Job description text
            jd_structured: Structured job requirements (optional)
        
        Returns:
            Dictionary containing match score and detailed analysis
        """
        # Parse job description
        if not jd_structured:
            jd_structured = self._parse_job_description(job_description)
        
        # A. Hard filters (Fail-Fast)
        hard_filters_result = self._check_hard_filters(resume_data, jd_structured, job_description)
        
        if not hard_filters_result['passed']:
            return {
                'overall_score': 0,
                'hard_filters': hard_filters_result,
                'soft_match': None,
                'recommendations': hard_filters_result['failures']
            }
        
        # B. Weighted scoring (Soft Match)
        soft_match_scores = self._calculate_soft_match(resume_data, jd_structured, job_description)
        
        # Calculate overall score
        overall_score = sum(
            soft_match_scores[key] * self.weights[key] / 100 
            for key in self.weights.keys()
        )
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            resume_data, jd_structured, soft_match_scores, hard_filters_result
        )
        
        return {
            'overall_score': round(overall_score, 2),
            'hard_filters': hard_filters_result,
            'soft_match': soft_match_scores,
            'recommendations': recommendations,
            'weights': self.weights
        }
    
    def _parse_job_description(self, jd_text: str) -> Dict:
        """Parse job description and extract structured information (English-focused)"""
        jd_lower = jd_text.lower()
        
        # Extract years of experience requirement (comprehensive English patterns)
        years_patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s*)?(?:professional\s*)?(?:relevant\s*)?experience',
            r'(\d+)\+?\s*years?\s*(?:of\s*)?exp',
            r'minimum\s*(?:of\s*)?(\d+)\s*years?',
            r'at\s*least\s*(\d+)\s*years?',
            r'(\d+)\+?\s*years?\s*experience',
            r'(\d+)\+?\s*years?\s*in\s*(?:the\s*)?(?:field|industry|role)',
            r'(\d+)\+?\s*years?\s*relevant',
            r'(\d+)\+?\s*years?\s*required',
            r'(\d+)\+?\s*years?\s*preferred',
            r'(\d+)\s*-\s*(\d+)\s*years?',  # Range like "3-5 years"
            r'(\d+)\s*to\s*(\d+)\s*years?',  # Range like "3 to 5 years"
            r'至少\s*(\d+)\s*年',  # Chinese
            r'(\d+)\s*年以上',  # Chinese
            r'(\d+)\s*年经验'  # Chinese
        ]
        years_required = None
        for pattern in years_patterns:
            match = re.search(pattern, jd_lower)
            if match:
                groups = match.groups()
                if len(groups) == 2:
                    # Range: take the minimum
                    years_required = int(groups[0])
                else:
                    years_required = int(groups[0])
                break
        
        # Extract location/work arrangement requirements
        location_keywords = {
            'onsite': ['onsite', 'on-site', 'on site', 'in-office', 'in office', 'office-based'],
            'remote': ['remote', 'work from home', 'wfh', 'telecommute', 'telecommuting'],
            'hybrid': ['hybrid', 'flexible', 'partially remote']
        }
        location_requirement = None
        for loc_type, keywords in location_keywords.items():
            for keyword in keywords:
                if keyword in jd_lower:
                    location_requirement = loc_type
                    break
            if location_requirement:
                break
        
        # Extract language requirements (comprehensive)
        language_patterns = {
            'english': [r'english\s*(?:fluent|proficient|required|mandatory)', 
                       r'fluent\s*in\s*english', r'native\s*english', r'english\s*native'],
            'chinese': [r'chinese\s*(?:fluent|proficient|required)', r'mandarin', 
                       r'cantonese', r'普通话', r'中文'],
            'spanish': [r'spanish\s*(?:fluent|proficient|required)'],
            'french': [r'french\s*(?:fluent|proficient|required)'],
            'german': [r'german\s*(?:fluent|proficient|required)']
        }
        language_requirements = []
        for lang, patterns in language_patterns.items():
            for pattern in patterns:
                if re.search(pattern, jd_lower):
                    language_requirements.append(lang)
                    break
        
        # Extract certification requirements (comprehensive)
        cert_patterns = [
            r'\b(cpa|certified\s*public\s*accountant)\b',
            r'\b(pmp|project\s*management\s*professional)\b',
            r'\b(cfa|chartered\s*financial\s*analyst)\b',
            r'\b(cissp|certified\s*information\s*systems\s*security\s*professional)\b',
            r'\b(aws\s*certified|aws\s*certification)\b',
            r'\b(azure\s*certified|azure\s*certification)\b',
            r'\b(gcp\s*certified|gcp\s*certification)\b',
            r'\b(pmi|project\s*management\s*institute)\b',
            r'\b(scrum\s*master|scrum\s*certified)\b',
            r'\b(itil|information\s*technology\s*infrastructure\s*library)\b',
            r'\b(cisco\s*ccna|ccnp|ccie)\b',
            r'\b(license|licensure|licensed)\b',
            r'\b(certification|certified|certificate)\b'
        ]
        cert_requirements = []
        for pattern in cert_patterns:
            match = re.search(pattern, jd_lower)
            if match:
                cert_name = match.group(1) if match.groups() else match.group(0)
                if cert_name not in cert_requirements:
                    cert_requirements.append(cert_name)
        
        # Extract technical skills (comprehensive tech stack)
        tech_skills = [
            # Programming Languages
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'c', 'go', 'golang',
            'rust', 'swift', 'kotlin', 'scala', 'ruby', 'php', 'perl', 'r', 'matlab',
            # Web Frameworks
            'react', 'vue', 'angular', 'svelte', 'next.js', 'nuxt', 'ember', 'backbone',
            'node.js', 'nodejs', 'express', 'nest.js', 'fastapi', 'django', 'flask',
            'spring', 'spring boot', 'laravel', 'symfony', 'rails', 'asp.net',
            # Databases
            'sql', 'mysql', 'postgresql', 'postgres', 'mongodb', 'mongo', 'redis',
            'cassandra', 'elasticsearch', 'dynamodb', 'oracle', 'sql server',
            'sqlite', 'neo4j', 'couchdb', 'firebase', 'firestore',
            # Cloud & DevOps
            'aws', 'amazon web services', 'azure', 'gcp', 'google cloud',
            'docker', 'kubernetes', 'k8s', 'jenkins', 'ci/cd', 'terraform',
            'ansible', 'chef', 'puppet', 'git', 'github', 'gitlab', 'bitbucket',
            # Tools & Platforms
            'linux', 'unix', 'windows', 'macos', 'html', 'css', 'sass', 'less',
            'webpack', 'babel', 'npm', 'yarn', 'maven', 'gradle',
            # Data & ML
            'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy',
            'spark', 'hadoop', 'kafka', 'airflow', 'tableau', 'power bi',
            # Mobile
            'ios', 'android', 'react native', 'flutter', 'xamarin',
            # Other
            'graphql', 'rest api', 'microservices', 'agile', 'scrum', 'jira', 'confluence'
        ]
        required_skills = []
        for skill in tech_skills:
            # Use word boundaries for better matching
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, jd_lower, re.IGNORECASE):
                if skill not in required_skills:
                    required_skills.append(skill)
        
        return {
            'years_required': years_required,
            'location': location_requirement,
            'languages': language_requirements,
            'certifications': cert_requirements,
            'skills': required_skills,
            'raw_text': jd_text
        }
    
    def _check_hard_filters(self, resume_data: Dict, jd_structured: Dict, 
                           jd_text: str) -> Dict:
        """Check hard filter conditions (English-focused)"""
        failures = []
        warnings = []
        
        # 1. Years of Experience Requirement
        # Check if candidate meets minimum years requirement
        if jd_structured.get('years_required'):
            resume_years = self._calculate_resume_years(resume_data)
            required_years = jd_structured['years_required']
            
            if resume_years < required_years:
                failures.append({
                    'filter': 'Years of Experience',
                    'requirement': f'{required_years}+ years',
                    'candidate': f'{resume_years} years',
                    'message': f'Insufficient years of experience: Required {required_years}+ years, candidate has {resume_years} years'
                })
            elif resume_years < required_years + 1:
                warnings.append({
                    'filter': 'Years of Experience',
                    'requirement': f'{required_years}+ years',
                    'candidate': f'{resume_years} years',
                    'message': f'Experience years close to minimum: Required {required_years}+ years, candidate has {resume_years} years'
                })
        
        # 2. Location/Work Arrangement (simplified - usually not a hard filter unless specified)
        # Note: This is typically not enforced as a hard filter unless explicitly required
        
        # 3. Language Requirements
        # Check if candidate has required language skills
        resume_languages = resume_data.get('languages', [])
        jd_languages = jd_structured.get('languages', [])
        
        if jd_languages:
            resume_lang_lower = [lang.lower() for lang in resume_languages]
            resume_lang_text = ' '.join(resume_lang_lower)
            missing_languages = []
            
            for jd_lang in jd_languages:
                jd_lang_lower = jd_lang.lower()
                found = False
                
                # Check direct match
                if jd_lang_lower in resume_lang_text:
                    found = True
                else:
                    # Check for synonyms/variations
                    lang_synonyms = {
                        'english': ['english', 'eng', 'native english', 'fluent english'],
                        'chinese': ['chinese', 'mandarin', 'cantonese', '中文', '普通话'],
                        'spanish': ['spanish', 'español'],
                        'french': ['french', 'français'],
                        'german': ['german', 'deutsch']
                    }
                    
                    if jd_lang_lower in lang_synonyms:
                        for synonym in lang_synonyms[jd_lang_lower]:
                            if synonym in resume_lang_text:
                                found = True
                                break
                
                if not found:
                    missing_languages.append(jd_lang)
            
            if missing_languages:
                failures.append({
                    'filter': 'Language Requirements',
                    'requirement': ', '.join(missing_languages),
                    'candidate': ', '.join(resume_languages) if resume_languages else 'Not mentioned',
                    'message': f'Missing required languages: {", ".join(missing_languages)}'
                })
        
        # 4. Critical Certifications/Licenses
        # Check if candidate has required professional certifications
        resume_certs = resume_data.get('certifications', [])
        jd_certs = jd_structured.get('certifications', [])
        
        if jd_certs:
            resume_cert_names = ' '.join([cert.get('name', '') for cert in resume_certs]).lower()
            missing_certs = []
            
            for jd_cert in jd_certs:
                jd_cert_lower = jd_cert.lower()
                found = False
                
                # Direct match
                if jd_cert_lower in resume_cert_names:
                    found = True
                else:
                    # Check for abbreviations and full forms
                    cert_variations = {
                        'cpa': ['cpa', 'certified public accountant'],
                        'pmp': ['pmp', 'project management professional'],
                        'cfa': ['cfa', 'chartered financial analyst'],
                        'cissp': ['cissp', 'certified information systems security professional'],
                        'aws': ['aws', 'amazon web services'],
                        'azure': ['azure', 'microsoft azure'],
                        'gcp': ['gcp', 'google cloud platform', 'google cloud']
                    }
                    
                    for cert_key, variations in cert_variations.items():
                        if cert_key in jd_cert_lower:
                            for variation in variations:
                                if variation in resume_cert_names:
                                    found = True
                                    break
                            break
                
                if not found:
                    missing_certs.append(jd_cert)
            
            if missing_certs:
                failures.append({
                    'filter': 'Critical Certifications',
                    'requirement': ', '.join(missing_certs),
                    'candidate': ', '.join([cert.get('name', '') for cert in resume_certs]) if resume_certs else 'None',
                    'message': f'Missing required certifications: {", ".join(missing_certs)}'
                })
        
        return {
            'passed': len(failures) == 0,
            'failures': failures,
            'warnings': warnings
        }
    
    def _calculate_resume_years(self, resume_data: Dict) -> float:
        """Calculate years of experience from resume (supports English formats)"""
        work_experience = resume_data.get('work_experience', [])
        if not work_experience:
            return 0.0
        
        total_years = 0.0
        for exp in work_experience:
            period = exp.get('period', '')
            if not period:
                continue
            
            period_lower = period.lower()
            
            # Extract years (supports various English formats)
            # Formats: "2020 - 2023", "2020-2023", "Jan 2020 - Dec 2023", etc.
            years = re.findall(r'\b(19|20)\d{2}\b', period)
            
            if len(years) >= 2:
                start_year = int(years[0])
                end_year = int(years[1])
                # Handle month precision if available
                months_diff = (end_year - start_year) * 12
                
                # Try to extract months for more precise calculation
                month_patterns = [
                    r'(jan|january|feb|february|mar|march|apr|april|may|jun|june|jul|july|aug|august|sep|september|oct|october|nov|november|dec|december)',
                    r'(\d{1,2})[/-](\d{4})'  # MM/YYYY or M/YYYY format
                ]
                
                # Calculate years difference
                total_years += max(0, end_year - start_year)
            elif len(years) == 1:
                # Only start year - assume current if "present" or "current" mentioned
                start_year = int(years[0])
                if 'present' in period_lower or 'current' in period_lower or 'now' in period_lower:
                    current_year = datetime.now().year
                    current_month = datetime.now().month
                    total_years += max(0, current_year - start_year)
                else:
                    # Assume ended recently (default to 1 year)
                    total_years += 1.0
            else:
                # Try to extract duration text like "3 years", "2.5 years"
                duration_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:years?|yrs?)', period_lower)
                if duration_match:
                    total_years += float(duration_match.group(1))
        
        return round(total_years, 1)
    
    def _calculate_soft_match(self, resume_data: Dict, jd_structured: Dict, 
                              jd_text: str) -> Dict:
        """Calculate soft match scores for each dimension"""
        scores = {}
        
        # 1. Skills match (30-40%)
        scores['skills'] = self._score_skills_match(resume_data, jd_structured, jd_text)
        
        # 2. Experience years (15-25%)
        scores['experience_years'] = self._score_experience_years(resume_data, jd_structured)
        
        # 3. Responsibilities semantic similarity (15-25%)
        scores['responsibilities'] = self._score_responsibilities_similarity(
            resume_data, jd_text
        )
        
        # 4. Industry/domain match (5-15%)
        scores['industry'] = self._score_industry_match(resume_data, jd_text)
        
        # 5. Education/certifications (5-10%)
        scores['education_cert'] = self._score_education_cert(resume_data, jd_structured, jd_text)
        
        # 6. Location and travel (0-10%)
        scores['location_travel'] = self._score_location_travel(resume_data, jd_structured)
        
        return scores
    
    def _score_skills_match(self, resume_data: Dict, jd_structured: Dict, 
                           jd_text: str) -> float:
        """Skills matching score using Jaccard similarity (English-focused)"""
        resume_skills = [s.lower().strip() for s in resume_data.get('skills', [])]
        jd_skills = [s.lower() for s in jd_structured.get('skills', [])]
        
        # Extract more skills from JD text using comprehensive tech stack
        jd_lower = jd_text.lower()
        comprehensive_tech_skills = [
            # Programming Languages
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'c', 'go', 'golang',
            'rust', 'swift', 'kotlin', 'scala', 'ruby', 'php', 'perl', 'r', 'matlab',
            # Web Frameworks
            'react', 'vue', 'angular', 'svelte', 'next.js', 'nuxt', 'ember', 'backbone',
            'node.js', 'nodejs', 'express', 'nest.js', 'fastapi', 'django', 'flask',
            'spring', 'spring boot', 'laravel', 'symfony', 'rails', 'asp.net',
            # Databases
            'sql', 'mysql', 'postgresql', 'postgres', 'mongodb', 'mongo', 'redis',
            'cassandra', 'elasticsearch', 'dynamodb', 'oracle', 'sql server',
            'sqlite', 'neo4j', 'couchdb', 'firebase', 'firestore',
            # Cloud & DevOps
            'aws', 'amazon web services', 'azure', 'gcp', 'google cloud',
            'docker', 'kubernetes', 'k8s', 'jenkins', 'ci/cd', 'terraform',
            'ansible', 'chef', 'puppet', 'git', 'github', 'gitlab', 'bitbucket',
            # Tools & Platforms
            'linux', 'unix', 'windows', 'macos', 'html', 'css', 'sass', 'less',
            'webpack', 'babel', 'npm', 'yarn', 'maven', 'gradle',
            # Data & ML
            'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy',
            'spark', 'hadoop', 'kafka', 'airflow', 'tableau', 'power bi',
            # Mobile
            'ios', 'android', 'react native', 'flutter', 'xamarin',
            # Other
            'graphql', 'rest api', 'microservices', 'agile', 'scrum', 'jira', 'confluence'
        ]
        
        for skill in comprehensive_tech_skills:
            # Use word boundaries for better matching
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, jd_lower, re.IGNORECASE):
                if skill not in jd_skills:
                    jd_skills.append(skill)
        
        if not jd_skills:
            return 50.0  # No clear skill requirements
        
        # Normalize skills (handle variations)
        skill_synonyms = {
            'node.js': ['node.js', 'nodejs', 'node'],
            'javascript': ['javascript', 'js', 'ecmascript'],
            'typescript': ['typescript', 'ts'],
            'postgresql': ['postgresql', 'postgres'],
            'mongodb': ['mongodb', 'mongo'],
            'amazon web services': ['aws', 'amazon web services'],
            'google cloud': ['gcp', 'google cloud', 'google cloud platform']
        }
        
        # Expand resume skills with synonyms
        expanded_resume_skills = set(resume_skills)
        for skill in resume_skills:
            for main_skill, synonyms in skill_synonyms.items():
                if skill in synonyms or any(syn in skill for syn in synonyms):
                    expanded_resume_skills.add(main_skill)
                    break
        
        # Expand JD skills with synonyms
        expanded_jd_skills = set(jd_skills)
        for skill in jd_skills:
            for main_skill, synonyms in skill_synonyms.items():
                if skill in synonyms or any(syn in skill for syn in synonyms):
                    expanded_jd_skills.add(main_skill)
                    break
        
        # Jaccard similarity
        intersection = len(expanded_resume_skills & expanded_jd_skills)
        union = len(expanded_resume_skills | expanded_jd_skills)
        
        if union == 0:
            return 0.0
        
        jaccard_score = (intersection / union) * 100
        
        # Partial match bonus (substring matching)
        partial_match_bonus = 0
        for jd_skill in expanded_jd_skills:
            if jd_skill not in expanded_resume_skills:
                for resume_skill in expanded_resume_skills:
                    # Check for partial matches
                    if jd_skill in resume_skill or resume_skill in jd_skill:
                        partial_match_bonus += 3
                        break
        
        final_score = min(100, jaccard_score * 0.85 + min(partial_match_bonus, 15))
        return round(final_score, 2)
    
    def _score_experience_years(self, resume_data: Dict, jd_structured: Dict) -> float:
        """Experience years score"""
        resume_years = self._calculate_resume_years(resume_data)
        required_years = jd_structured.get('years_required')
        
        if not required_years:
            return 75.0  # No clear requirement, give medium-high score
        
        if resume_years >= required_years:
            # Exceeds requirement, score decreases (avoid over-matching)
            excess = resume_years - required_years
            if excess <= 2:
                return 100.0
            elif excess <= 5:
                return 90.0
            else:
                return max(70.0, 100 - (excess - 5) * 5)
        else:
            # Below requirement, deduct proportionally
            ratio = resume_years / required_years
            return max(0, ratio * 80)
    
    def _score_responsibilities_similarity(self, resume_data: Dict, jd_text: str) -> float:
        """Responsibilities semantic similarity score (English-focused)"""
        # Extract responsibility descriptions from resume
        resume_descriptions = []
        for exp in resume_data.get('work_experience', []):
            desc = exp.get('description', [])
            if isinstance(desc, list):
                resume_descriptions.extend(desc)
            elif isinstance(desc, str):
                resume_descriptions.append(desc)
        
        resume_text = ' '.join(resume_descriptions)
        
        if not resume_text or not jd_text:
            return 50.0
        
        jd_lower = jd_text.lower()
        resume_lower = resume_text.lower()
        
        # Comprehensive responsibility keywords (English-focused)
        responsibility_keywords = [
            # Development & Engineering
            'develop', 'development', 'design', 'implement', 'implementation',
            'build', 'create', 'construct', 'architect', 'engineer',
            # Management & Leadership
            'manage', 'management', 'lead', 'leadership', 'direct', 'coordinate',
            'oversee', 'supervise', 'guide', 'mentor', 'train',
            # Operations & Maintenance
            'maintain', 'maintenance', 'operate', 'operational', 'support',
            'troubleshoot', 'debug', 'fix', 'resolve', 'deploy',
            # Optimization & Analysis
            'optimize', 'optimization', 'analyze', 'analysis', 'evaluate',
            'improve', 'enhance', 'refine', 'tune', 'performance',
            # Collaboration & Communication
            'collaborate', 'collaboration', 'work with', 'partner', 'communicate',
            'coordinate', 'cooperation', 'team', 'cross-functional',
            # Project & Task Management
            'deliver', 'delivery', 'execute', 'execution', 'complete',
            'achieve', 'accomplish', 'meet', 'exceed', 'project',
            # Technical Actions
            'code', 'programming', 'program', 'script', 'configure',
            'integrate', 'integration', 'test', 'testing', 'qa',
            'document', 'documentation', 'review', 'code review'
        ]
        
        matched_keywords = 0
        for keyword in responsibility_keywords:
            # Use word boundaries for better matching
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, jd_lower) and re.search(pattern, resume_lower):
                matched_keywords += 1
        
        base_score = (matched_keywords / len(responsibility_keywords)) * 100 if responsibility_keywords else 50
        
        # Additional scoring: check for similar phrases
        # Common responsibility phrases
        responsibility_phrases = [
            r'responsible for',
            r'worked on',
            r'developed and maintained',
            r'designed and implemented',
            r'collaborated with',
            r'managed team',
            r'led project',
            r'improved performance'
        ]
        
        phrase_matches = 0
        for phrase in responsibility_phrases:
            if re.search(phrase, jd_lower) and re.search(phrase, resume_lower):
                phrase_matches += 1
        
        phrase_bonus = (phrase_matches / len(responsibility_phrases)) * 20 if responsibility_phrases else 0
        
        final_score = min(100, base_score * 0.8 + phrase_bonus)
        return round(final_score, 2)
    
    def _score_industry_match(self, resume_data: Dict, jd_text: str) -> float:
        """Industry/domain matching score (English-focused)"""
        # Comprehensive industry keywords
        industries = {
            'technology': ['tech', 'technology', 'software', 'it', 'information technology',
                          'saas', 'cloud', 'internet', 'web', 'digital', 'cyber'],
            'finance': ['finance', 'financial', 'banking', 'investment', 'fintech',
                       'trading', 'wealth management', 'asset management', 'insurance'],
            'healthcare': ['healthcare', 'health', 'medical', 'pharmaceutical', 'pharma',
                          'biotech', 'biotechnology', 'hospital', 'clinical'],
            'manufacturing': ['manufacturing', 'production', 'industrial', 'factory',
                            'automotive', 'aerospace', 'engineering'],
            'retail': ['retail', 'e-commerce', 'ecommerce', 'consumer', 'shopping',
                      'marketplace', 'merchandise'],
            'consulting': ['consulting', 'advisory', 'professional services', 'strategy'],
            'education': ['education', 'educational', 'learning', 'academic', 'university',
                         'school', 'training', 'edtech'],
            'media': ['media', 'entertainment', 'publishing', 'broadcast', 'journalism',
                     'content', 'advertising', 'marketing'],
            'telecommunications': ['telecom', 'telecommunications', 'communications', 'wireless'],
            'energy': ['energy', 'oil', 'gas', 'renewable', 'solar', 'wind', 'power'],
            'real estate': ['real estate', 'property', 'construction', 'architecture'],
            'logistics': ['logistics', 'supply chain', 'transportation', 'shipping', 'warehouse']
        }
        
        resume_text = json.dumps(resume_data, ensure_ascii=False).lower()
        jd_lower = jd_text.lower()
        
        resume_industries = set()
        jd_industries = set()
        
        for industry, keywords in industries.items():
            for keyword in keywords:
                if keyword in resume_text:
                    resume_industries.add(industry)
                if keyword in jd_lower:
                    jd_industries.add(industry)
        
        if not jd_industries:
            return 70.0  # No clear industry requirement
        
        if not resume_industries:
            return 30.0  # No industry info in resume
        
        # Calculate match ratio
        matched = len(resume_industries & jd_industries)
        total = len(jd_industries)
        
        return (matched / total) * 100 if total > 0 else 50.0
    
    def _score_education_cert(self, resume_data: Dict, jd_structured: Dict, 
                              jd_text: str) -> float:
        """教育/证书评分"""
        score = 0.0
        max_score = 100.0
        
        # 教育背景（50分）
        education = resume_data.get('education', [])
        if education:
            score += 50
        
        # 证书匹配（50分）
        resume_certs = resume_data.get('certifications', [])
        jd_certs = jd_structured.get('certifications', [])
        
        if jd_certs:
            resume_cert_names = ' '.join([cert.get('name', '') for cert in resume_certs]).lower()
            matched_certs = sum(1 for cert in jd_certs if cert.lower() in resume_cert_names)
            cert_score = (matched_certs / len(jd_certs)) * 50
            score += cert_score
        else:
            # If no certification requirement, bonus for having certifications
            if resume_certs:
                score += 30
        
        return min(100, score)
    
    def _score_location_travel(self, resume_data: Dict, jd_structured: Dict) -> float:
        """Location and travel score"""
        # Simplified handling: give medium score if no clear location conflict
        # In practice, more complex geographic location matching is needed
        return 70.0
    
    def _generate_recommendations(self, resume_data: Dict, jd_structured: Dict,
                                 soft_scores: Dict, hard_filters: Dict) -> List[str]:
        """Generate improvement recommendations (English-focused)"""
        recommendations = []
        
        # Generate recommendations based on scores
        if soft_scores['skills'] < 60:
            top_skills = jd_structured.get('skills', [])[:5]
            recommendations.append(
                f"Skills match score is low ({soft_scores['skills']:.1f}/100). "
                f"Recommendation: Highlight relevant technical skills in your resume, "
                f"especially: {', '.join(top_skills) if top_skills else 'skills mentioned in job description'}"
            )
        
        if soft_scores['experience_years'] < 70:
            recommendations.append(
                f"Experience years match score is low ({soft_scores['experience_years']:.1f}/100). "
                f"Recommendation: Provide more detailed project descriptions and emphasize "
                f"depth of experience in relevant domains"
            )
        
        if soft_scores['responsibilities'] < 60:
            recommendations.append(
                f"Responsibilities match score is low ({soft_scores['responsibilities']:.1f}/100). "
                f"Recommendation: Use similar action verbs and keywords from the job description "
                f"when describing your work responsibilities (e.g., 'develop', 'design', 'implement', 'manage', 'lead')"
            )
        
        if soft_scores['industry'] < 60:
            recommendations.append(
                f"Industry match score is low ({soft_scores['industry']:.1f}/100). "
                f"Recommendation: Highlight relevant industry experience and domain knowledge "
                f"in your resume"
            )
        
        if soft_scores['education_cert'] < 70:
            recommendations.append(
                f"Education/Certification match score is low ({soft_scores['education_cert']:.1f}/100). "
                f"Recommendation: If eligible, consider obtaining relevant professional certifications "
                f"mentioned in the job description"
            )
        
        # Hard filter warnings
        for warning in hard_filters.get('warnings', []):
            recommendations.append(f"⚠️ {warning['message']}")
        
        if not recommendations:
            recommendations.append("Resume match score is good! Continue optimizing details for even better results.")
        
        return recommendations
