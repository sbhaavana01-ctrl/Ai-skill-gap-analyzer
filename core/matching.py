import re
import logging
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)

def clean_text(text: str) -> str:
    """
    Lowercase and normalize text. Retains dots, hyphens, hashes, and plusses 
    (e.g., 'React.js', 'C++', 'CI/CD', 'C#') to preserve technical term accuracy.
    """
    if not text:
        return ""
    text = text.lower()
    # Replace common line endings and special chars, keeping technical punctuation
    text = re.sub(r'[^\w\s\.\-\#\+]', ' ', text)
    # Collapse multiple whitespaces
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def match_skills(user_text: str, required_skills: list, threshold: float = 0.15) -> dict:
    """
    Computes TF-IDF representations for the user text and each skill.
    Calculates cosine similarity between vectors.
    Enhances matching using technical keyword aliases to counteract 
    document-length discrepancies in long PDFs.
    """
    cleaned_user = clean_text(user_text)
    
    matched = []
    missing = []
    scores = {}
    
    # Skill aliases map for robust keyword matching
    skill_aliases = {
        "Git & Version Control": ["git", "github", "gitlab", "bitbucket", "version control"],
        "Python Programming": ["python", "py"],
        "Java Programming": ["java"],
        "Data Structures & Algorithms": ["data structures", "algorithms", "dsa", "trees", "graphs", "sorting"],
        "SQL Databases": ["sql", "mysql", "sqlite", "mariadb", "oracle", "database", "rdbms"],
        "Software Testing & QA": ["testing", "qa", "quality assurance", "test automation", "unit testing"],
        "Object-Oriented Programming (OOP)": ["oop", "object oriented", "object-oriented", "classes", "inheritance", "polymorphism"],
        "Deep Learning": ["deep learning", "ann", "cnn", "rnn", "lstm", "neural network", "neural networks"],
        "PyTorch & TensorFlow": ["pytorch", "tensorflow", "keras"],
        "NLP & Large Language Models": ["nlp", "natural language processing", "llm", "llms", "gpt", "bert", "transformers", "huggingface"],
        "Computer Vision": ["computer vision", "opencv", "image processing", "cnn", "yolo"],
        "Machine Learning": ["machine learning", "ml", "supervised", "unsupervised", "regression", "classification"],
        "Probability & Statistics": ["probability", "statistics", "stats", "hypothesis testing", "ab testing"],
        "Data Visualization": ["data visualization", "matplotlib", "seaborn", "charts", "plots"],
        "Pandas & NumPy": ["pandas", "numpy", "dataframe", "numpy arrays"],
        "Data Cleaning & Wrangling": ["data cleaning", "data wrangling", "preprocessing", "imputation"],
        "Network Security": ["network security", "firewalls", "wireshark", "routing", "switching", "dns"],
        "Cryptography": ["cryptography", "encryption", "decryption", "ssh", "ssl", "tls", "rsa", "aes"],
        "Linux & Bash Scripting": ["linux", "bash", "shell", "scripting", "ubuntu", "centos", "redhat"],
        "Cybersecurity Practices (Pentesting)": ["pentesting", "penetration testing", "ethical hacking", "metasploit", "vulnerability"],
        "AWS (Amazon Web Services)": ["aws", "amazon web services", "ec2", "s3", "rds", "lambda", "iam"],
        "Docker Containers": ["docker", "container", "containers", "dockerfile"],
        "Kubernetes Orchestration": ["kubernetes", "k8s", "helm", "orchestration"],
        "Terraform (IaC)": ["terraform", "iac", "infrastructure as code"],
        "Cloud Architecture": ["cloud architecture", "solutions architect", "cloud design", "multicloud", "hybrid cloud"],
        "CI/CD Pipelines (Jenkins)": ["ci/cd", "jenkins", "github actions", "gitlab ci", "pipelines"],
        "Ansible Configuration": ["ansible", "playbook", "configuration management"],
        "UI/UX Design Tools (Figma)": ["figma", "sketch", "adobe xd", "ui", "ux", "design tools"],
        "UX Research & Usability Testing": ["ux research", "usability testing", "user research", "interviews", "wireframes"],
        "Visual Design & Wireframing": ["visual design", "wireframing", "wireframes", "typography", "color theory"],
        "JavaScript Programming": ["javascript", "js", "es6"],
        "HTML & CSS": ["html", "css", "html5", "css3", "sass", "less"],
        "React.js": ["react", "react.js", "reactjs", "redux"],
        "Node.js & Express.js": ["node", "node.js", "nodejs", "express", "express.js"],
        "NoSQL Databases (MongoDB)": ["nosql", "mongodb", "mongo", "document store"],
        "RESTful APIs": ["rest", "api", "apis", "restful", "json api"],
        "Kotlin Programming": ["kotlin"],
        "Android Development (SDK)": ["android", "android sdk", "android studio", "compose", "jetpack"],
        "Excel & Data Analysis": ["excel", "spreadsheet", "spreadsheets", "pivot table", "vlookup"],
        "Tableau & Power BI": ["tableau", "power bi", "powerbi", "dax"],
        "scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
        "MLOps": ["mlops", "mlflow", "kubeflow", "model deployment", "dvc"],
        "Django & Flask": ["django", "flask"],
        "PostgreSQL": ["postgresql", "postgres", "psql"],
        "Redis Caching": ["redis", "caching", "cache"],
        "Responsive Web Design": ["responsive", "media queries", "mobile-first", "flexbox", "grid"],
        "Test Automation (Selenium)": ["selenium", "webdriver", "test automation", "pytest", "unittest"],
        "JIRA & Agile PM": ["jira", "agile", "scrum", "kanban", "project management"]
    }

    for skill in required_skills:
        cleaned_skill = clean_text(skill)
        
        # 1. Cosine similarity via TF-IDF
        corpus = [cleaned_user, cleaned_skill]
        try:
            vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
            tfidf = vectorizer.fit_transform(corpus)
            similarity = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
        except Exception as e:
            logger.debug(f"TF-IDF vectorization failed for {skill}: {str(e)}")
            similarity = 0.0
            
        # 2. Check for exact alias or substring match in cleaned user text
        has_keyword = False
        aliases = skill_aliases.get(skill, [skill.lower()])
        for alias in aliases:
            # Treat alias as a regex whole word match where appropriate,
            # or custom boundary handling for symbols like .js, c++, c#
            escaped_alias = re.escape(alias.lower())
            
            # If the alias ends with non-word character (like C++ or .js),
            # match with word boundary on left, and optional trailing boundary.
            if re.search(r'[^a-zA-Z0-9]$', alias):
                pattern = r'\b' + escaped_alias
            else:
                pattern = r'\b' + escaped_alias + r'\b'
                
            if re.search(pattern, cleaned_user):
                has_keyword = True
                break
                
        # 3. Boost score if keyword matches
        final_score = similarity
        if has_keyword:
            final_score = max(similarity, threshold + 0.1) # Elevate above matching threshold
            
        scores[skill] = round(final_score, 3)
        
        if final_score >= threshold:
            matched.append(skill)
        else:
            missing.append(skill)
            
    match_percentage = int((len(matched) / len(required_skills)) * 100) if required_skills else 0
    
    return {
        "matched": matched,
        "missing": missing,
        "match_percentage": match_percentage,
        "scores": scores
    }
