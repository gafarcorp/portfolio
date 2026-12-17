"""Text of the two CVs.

Edit this file to update your CV, then run:  python -m cv_builder.build_cv

The English and French versions are written separately (not translated word
for word) and follow the usual conventions for Canada, Australia and
international tech employers: single column, no photo, no date of birth, no
marital status, reverse-chronological order, plain section headings.
Only facts from your CV, LinkedIn and the SafeCross paper are used.
"""

NAME = "Abdougafar BADANAEGOUGNON"
EMAIL = "gafarbadana@outlook.com"
GITHUB = "github.com/gafarcorp"
LINKEDIN = "linkedin.com/in/abdougafar-badanaegougnon-b56767232"
PAPER = "doi.org/10.5281/zenodo.20342455"

CV = {
    "en": {
        "file": "Abdougafar_Badanaegougnon_CV_EN.pdf",
        "lang_tag": "en",
        "title_line": "AI/ML Engineer | Python Developer",
        "location": "Bangalore, India | Open to relocation and remote work",
        "headings": {
            "summary": "PROFESSIONAL SUMMARY",
            "skills": "TECHNICAL SKILLS",
            "projects": "SELECTED PROJECTS",
            "experience": "PROFESSIONAL EXPERIENCE",
            "education": "EDUCATION",
            "certs": "CERTIFICATIONS",
            "publication": "PUBLICATION AND CONFERENCE",
            "languages": "LANGUAGES",
        },
        "summary": (
            "AI/ML engineer and Python developer completing a Master of Computer Applications in AI and Machine "
            "Learning, with a cybersecurity degree and professional experience in networks and web development. "
            "Builds machine learning systems end to end: data collection, feature engineering, model training and "
            "evaluation, explainability (SHAP, Integrated Gradients) and deployment with FastAPI, Docker and MLflow. "
            "Applies NLP, computer vision and anomaly detection to security, industrial and healthcare problems. "
            "Seeking AI/ML engineering, Python development or data science roles (freelance, on-site or full-time)."
        ),
        "skills": [
            ("Languages", "Python, SQL, Java, PHP, JavaScript, HTML/CSS, Bash"),
            ("Machine learning", "scikit-learn, XGBoost, Random Forest, SVM, feature engineering, model evaluation, SHAP, LIME"),
            ("Deep learning and NLP", "PyTorch, TensorFlow, CNN, Transformers (BERT), NLTK, TF-IDF"),
            ("Computer vision", "OpenCV, background subtraction (MOG2), optical flow, image classification"),
            ("Data", "Pandas, NumPy, Matplotlib, exploratory data analysis, time-series feature engineering"),
            ("Backend and MLOps", "FastAPI, Flask, REST APIs, Docker, MLflow, DVC, GitHub Actions (CI/CD), Kubernetes, AWS (ECR, EKS), Streamlit"),
            ("Databases", "PostgreSQL, MySQL"),
            ("Systems, security, networks", "Linux (Ubuntu, Debian, Kali), Windows Server, Git/GitHub, vulnerability assessment (CVE), ISO 27001, TCP/IP, VLAN, DNS/DHCP"),
        ],
        "projects": [
            {
                "name": "Automated CVE Severity Prediction (NLP)",
                "stack": "Python, BERT, TF-IDF, XGBoost, SHAP, Streamlit",
                "bullets": [
                    "Built a pipeline that predicts the severity of software vulnerabilities from their text descriptions, from NVD API data collection to a live Streamlit dashboard.",
                    "Compared four models (Logistic Regression, Random Forest, XGBoost, fine-tuned BERT); the best model reached 94.4% test accuracy.",
                    "Added SHAP and Integrated Gradients to explain which words drive each prediction.",
                ],
            },
            {
                "name": "Industrial Predictive Maintenance and Sensor Anomaly Detection",
                "stack": "Python, PyTorch, Isolation Forest, XGBoost, SHAP, FastAPI, Docker",
                "bullets": [
                    "Built an end-to-end monitoring system combining a PyTorch and Isolation Forest ensemble for anomaly detection with an XGBoost model for Remaining Useful Life prediction.",
                    "Engineered time-series features (rolling statistics, EMA, lag features) and used SHAP to explain failure-risk drivers in real time.",
                    "Deployed as a containerized FastAPI and Streamlit application with Docker.",
                ],
            },
            {
                "name": "Healthcare AI Platform and MLOps Design",
                "stack": "Python, SQL, XGBoost, MLflow, DVC, FastAPI, Docker, Kubernetes, AWS EKS, GitHub Actions",
                "bullets": [
                    "Designed an end-to-end platform to predict high-risk patient visits and insurance claim outcomes (paid, pending, rejected).",
                    "Set up experiment tracking (MLflow), data versioning (DVC), a FastAPI and Pydantic serving layer, PSI-based drift detection and CI/CD with GitHub Actions.",
                ],
            },
            {
                "name": "Early Detection of Tuberculosis from Chest X-rays",
                "stack": "Python, deep learning, CNN",
                "bullets": [
                    "Implemented a convolutional neural network that classifies chest X-ray images as Normal or Tuberculosis-positive.",
                ],
            },
            {
                "name": "Video Intrusion Detection (Classical Computer Vision)",
                "stack": "Python, OpenCV, scikit-learn, NumPy",
                "bullets": [
                    "Built a pipeline using MOG2 background subtraction, Farneback optical flow and five engineered motion features, classified with an RBF-kernel SVM.",
                    "Evaluated with accuracy, precision, recall, F1-score and AUC-ROC.",
                ],
            },
            {
                "name": "SafeCross: Cross-Platform Child Safety Framework (Research)",
                "stack": "Multimodal AI, transformers, computer vision, acoustic analysis",
                "bullets": [
                    "First author of a paper on a multimodal framework (text, image and voice) with a centralized parental dashboard.",
                    "Results reported in the paper: 39.8% less effort to manage parental controls; 67% of cross-platform threats detected that single-platform tools would miss.",
                ],
            },
        ],
        "experience": [
            {
                "role": "Cybersecurity and Network Security Intern",
                "org": "ANID, National Identification Agency, Togo",
                "period": "Apr 2024 - Feb 2025",
                "bullets": [
                    "Assessed newly published vulnerabilities (CVE) and evaluated the associated threats.",
                    "Supported ISO 27001 compliance activities and cybersecurity resilience projects.",
                    "Helped configure and secure network information systems.",
                    "Wrote technical documentation and procedures; worked with cross-functional teams to strengthen the organization's security posture.",
                ],
            },
            {
                "role": "Freelance Web Application Developer",
                "org": "Creative Web, Lome, Togo",
                "period": "Aug 2023 - Aug 2025",
                "bullets": [
                    "Designed and built dynamic PHP web applications tailored to each client's requirements.",
                    "Optimized applications for performance and maintainability.",
                    "Worked directly with clients through every phase of the development cycle.",
                ],
            },
            {
                "role": "Network Engineering Intern",
                "org": "NG-STARs, Togo",
                "period": "Oct 2023 - Jan 2024",
                "bullets": [
                    "Took part in setting up enterprise networks and a voice-over-IP infrastructure.",
                    "Supported IT infrastructure audits and maintenance; configured network monitoring and management tools.",
                    "Provided advanced technical support to enterprise users.",
                ],
            },
            {
                "role": "IT Support and PHP Developer",
                "org": "Hotel la Douceur, Togo",
                "period": "Jan 2023 - Aug 2023",
                "bullets": [
                    "Provided level-1 application support and maintained the hotel's administration software.",
                    "Contributed to application development; tracked inventory and produced daily operational analysis.",
                ],
            },
        ],
        "education": [
            ("Master of Computer Applications (MCA), AI and Machine Learning", "JAIN (Deemed to be University), Bangalore, India", "Expected 2027"),
            ("Bachelor's degree in Cybersecurity", "University of Kara, Kara, Togo", "2020 - 2023"),
        ],
        "certs": [
            "Machine Learning with Python: Foundations, LinkedIn (Apr 2026)",
            "Python Data Structures and Algorithms, LinkedIn (Nov 2025)",
            "Fundamentals of Artificial Intelligence, Jain Group of Institutions (Oct 2025)",
            "Network Architecture, Jain Group of Institutes (Oct 2025)",
            "Ordered Data Structures, University of Illinois Urbana-Champaign (Oct 2025)",
            "Artificial Intelligence Foundations: Thinking Machines, LinkedIn",
            "Machine Learning with Python, Great Learning Academy",
        ],
        "publication": [
            "Badanaegougnon A., Ashraf K., Mouhammed N. H., Bremnavas I. (2026). To Integrate the System with Popular Gaming "
            "Platforms and Social Media Apps Ensuring Comprehensive Coverage of Children's Online Activities. Zenodo. " + PAPER,
            "Participant, International Conference on AI-Driven Innovations and Applications (IC-AIDA 2026), JAIN, 10-11 April 2026.",
        ],
        "languages": "French: native or bilingual | English: professional working proficiency",
    },
    "fr": {
        "file": "Abdougafar_Badanaegougnon_CV_FR.pdf",
        "lang_tag": "fr",
        "title_line": "Ingénieur IA/ML | Développeur Python",
        "location": "Bangalore, Inde | Ouvert à la relocalisation et au télétravail",
        "headings": {
            "summary": "PROFIL PROFESSIONNEL",
            "skills": "COMPÉTENCES TECHNIQUES",
            "projects": "PROJETS PRINCIPAUX",
            "experience": "EXPÉRIENCE PROFESSIONNELLE",
            "education": "FORMATION",
            "certs": "CERTIFICATIONS",
            "publication": "PUBLICATION ET CONFÉRENCE",
            "languages": "LANGUES",
        },
        "summary": (
            "Ingénieur IA/ML et développeur Python, en cours de Master of Computer Applications (MCA) en IA et machine "
            "learning, titulaire d'une licence en cybersécurité et doté d'une expérience en réseaux et développement web. "
            "Conçoit des systèmes de machine learning de bout en bout : collecte des données, ingénierie des variables, "
            "entraînement et évaluation des modèles, explicabilité (SHAP, Integrated Gradients) et déploiement avec "
            "FastAPI, Docker et MLflow. Applique le NLP, la vision par ordinateur et la détection d'anomalies à des "
            "problèmes de sécurité, d'industrie et de santé. Recherche un poste d'ingénieur IA/ML, de développeur Python "
            "ou de data scientist (freelance, sur site ou à temps plein)."
        ),
        "skills": [
            ("Langages", "Python, SQL, Java, PHP, JavaScript, HTML/CSS, Bash"),
            ("Machine learning", "scikit-learn, XGBoost, Random Forest, SVM, ingénierie des variables, évaluation de modèles, SHAP, LIME"),
            ("Deep learning et NLP", "PyTorch, TensorFlow, CNN, Transformers (BERT), NLTK, TF-IDF"),
            ("Vision par ordinateur", "OpenCV, soustraction d'arrière-plan (MOG2), flux optique, classification d'images"),
            ("Données", "Pandas, NumPy, Matplotlib, analyse exploratoire, variables de séries temporelles"),
            ("Backend et MLOps", "FastAPI, Flask, API REST, Docker, MLflow, DVC, GitHub Actions (CI/CD), Kubernetes, AWS (ECR, EKS), Streamlit"),
            ("Bases de données", "PostgreSQL, MySQL"),
            ("Systèmes, sécurité, réseaux", "Linux (Ubuntu, Debian, Kali), Windows Server, Git/GitHub, évaluation de vulnérabilités (CVE), ISO 27001, TCP/IP, VLAN, DNS/DHCP"),
        ],
        "projects": [
            {
                "name": "Prédiction automatisée de la gravité des CVE (NLP)",
                "stack": "Python, BERT, TF-IDF, XGBoost, SHAP, Streamlit",
                "bullets": [
                    "Réalisation d'une chaîne qui prédit la gravité des vulnérabilités logicielles à partir de leur description, de la collecte via l'API NVD jusqu'à un tableau de bord Streamlit en ligne.",
                    "Comparaison de quatre modèles (régression logistique, Random Forest, XGBoost, BERT affiné) ; le meilleur atteint 94,4 % de précision sur le jeu de test.",
                    "Ajout de SHAP et d'Integrated Gradients pour expliquer les mots qui guident chaque prédiction.",
                ],
            },
            {
                "name": "Maintenance prédictive industrielle et détection d'anomalies sur capteurs",
                "stack": "Python, PyTorch, Isolation Forest, XGBoost, SHAP, FastAPI, Docker",
                "bullets": [
                    "Conception d'un système de surveillance de bout en bout associant un ensemble PyTorch et Isolation Forest (détection d'anomalies) à un modèle XGBoost (prédiction de la durée de vie restante).",
                    "Construction de variables de séries temporelles (statistiques glissantes, EMA, variables retardées) et explication en temps réel des facteurs de risque avec SHAP.",
                    "Déploiement sous forme d'application FastAPI et Streamlit conteneurisée avec Docker.",
                ],
            },
            {
                "name": "Plateforme IA pour la santé et conception MLOps",
                "stack": "Python, SQL, XGBoost, MLflow, DVC, FastAPI, Docker, Kubernetes, AWS EKS, GitHub Actions",
                "bullets": [
                    "Conception d'une plateforme de bout en bout pour prédire les visites de patients à haut risque et l'issue des demandes de remboursement (payées, en attente, rejetées).",
                    "Mise en place du suivi d'expériences (MLflow), du versionnage des données (DVC), d'une couche de service FastAPI et Pydantic, de la détection de dérive par PSI et d'une CI/CD avec GitHub Actions.",
                ],
            },
            {
                "name": "Détection précoce de la tuberculose sur radiographies thoraciques",
                "stack": "Python, deep learning, CNN",
                "bullets": [
                    "Implémentation d'un réseau de neurones convolutif qui classe les radiographies thoraciques en Normal ou Positif à la tuberculose.",
                ],
            },
            {
                "name": "Détection d'intrusion vidéo (vision par ordinateur classique)",
                "stack": "Python, OpenCV, scikit-learn, NumPy",
                "bullets": [
                    "Réalisation d'une chaîne combinant soustraction d'arrière-plan MOG2, flux optique de Farneback et cinq variables de mouvement, classées par un SVM à noyau RBF.",
                    "Évaluation par l'exactitude, la précision, le rappel, le F1-score et l'AUC-ROC.",
                ],
            },
            {
                "name": "SafeCross : cadre de protection des enfants entre plateformes (recherche)",
                "stack": "IA multimodale, transformers, vision par ordinateur, analyse acoustique",
                "bullets": [
                    "Premier auteur d'un article sur un cadre multimodal (texte, image et voix) doté d'un tableau de bord parental centralisé.",
                    "Résultats rapportés dans l'article : 39,8 % d'effort en moins pour gérer les contrôles parentaux ; 67 % des menaces entre plateformes détectées, que des outils limités à une plateforme auraient manquées.",
                ],
            },
        ],
        "experience": [
            {
                "role": "Stagiaire en cybersécurité et sécurité des réseaux",
                "org": "ANID, Agence Nationale d'Identification, Togo",
                "period": "avr. 2024 - févr. 2025",
                "bullets": [
                    "Évaluation des vulnérabilités nouvellement publiées (CVE) et des menaces associées.",
                    "Appui aux activités de conformité ISO 27001 et aux projets de résilience en cybersécurité.",
                    "Contribution à la configuration et à la sécurisation des systèmes d'information réseau.",
                    "Rédaction de documentation et de procédures techniques ; collaboration avec des équipes transverses pour renforcer la posture de sécurité de l'organisation.",
                ],
            },
            {
                "role": "Développeur d'applications web freelance",
                "org": "Creative Web, Lomé, Togo",
                "period": "août 2023 - août 2025",
                "bullets": [
                    "Conception et développement d'applications web dynamiques en PHP, adaptées aux besoins de chaque client.",
                    "Optimisation des applications pour la performance et la maintenabilité.",
                    "Travail direct avec les clients à chaque étape du cycle de développement.",
                ],
            },
            {
                "role": "Stagiaire en ingénierie réseau",
                "org": "NG-STARs, Togo",
                "period": "oct. 2023 - janv. 2024",
                "bullets": [
                    "Participation à la mise en place de réseaux d'entreprise et d'une infrastructure de voix sur IP.",
                    "Appui aux audits et à la maintenance de l'infrastructure informatique ; configuration d'outils de supervision et de gestion réseau.",
                    "Support technique avancé auprès des utilisateurs en entreprise.",
                ],
            },
            {
                "role": "Support informatique et développeur PHP",
                "org": "Hôtel la Douceur, Togo",
                "period": "janv. 2023 - août 2023",
                "bullets": [
                    "Support applicatif de niveau 1 et maintenance du logiciel d'administration de l'hôtel.",
                    "Participation au développement d'applications ; suivi des stocks et analyse quotidienne de l'activité.",
                ],
            },
        ],
        "education": [
            ("Master of Computer Applications (MCA), IA et machine learning", "JAIN (Deemed to be University), Bangalore, Inde", "Diplôme prévu en 2027"),
            ("Licence en cybersécurité", "Université de Kara, Kara, Togo", "2020 - 2023"),
        ],
        "certs": [
            "Machine Learning with Python: Foundations, LinkedIn (avr. 2026)",
            "Python Data Structures and Algorithms, LinkedIn (nov. 2025)",
            "Fundamentals of Artificial Intelligence, Jain Group of Institutions (oct. 2025)",
            "Network Architecture, Jain Group of Institutes (oct. 2025)",
            "Ordered Data Structures, University of Illinois Urbana-Champaign (oct. 2025)",
            "Artificial Intelligence Foundations: Thinking Machines, LinkedIn",
            "Machine Learning with Python, Great Learning Academy",
        ],
        "publication": [
            "Badanaegougnon A., Ashraf K., Mouhammed N. H., Bremnavas I. (2026). To Integrate the System with Popular Gaming "
            "Platforms and Social Media Apps Ensuring Comprehensive Coverage of Children's Online Activities. Zenodo. " + PAPER,
            "Participant, International Conference on AI-Driven Innovations and Applications (IC-AIDA 2026), JAIN, 10 et 11 avril 2026.",
        ],
        "languages": "Français : langue maternelle ou bilingue | Anglais : maîtrise professionnelle",
    },
}
