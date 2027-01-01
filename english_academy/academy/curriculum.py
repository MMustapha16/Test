LEVELS = ["A1", "A2", "B1", "B2", "C1"]
SKILLS = ["reading", "writing", "speaking"]

LESSONS = [
    {
        "id": "a1-present-yourself",
        "level": "A1",
        "theme": "Vie quotidienne",
        "title": "Se présenter et parler de son travail",
        "reading": {
            "text": "Hello! My name is Lina. I am from France. I work as a nurse in a small hospital. I like music and I speak French and a little English.",
            "vocabulary": [
                {"term": "name", "translation": "prénom"},
                {"term": "from", "translation": "originaire de"},
                {"term": "nurse", "translation": "infirmier ou infirmière"},
                {"term": "hospital", "translation": "hôpital"}
            ],
            "questions": [
                {"id": "q1", "prompt": "What is the person's name?", "options": ["Lina", "Tom", "Sarah"], "answer": "Lina"},
                {"id": "q2", "prompt": "Where does she work?", "options": ["In a school", "In a small hospital", "In a bank"], "answer": "In a small hospital"},
                {"id": "q3", "prompt": "Which languages does she speak?", "options": ["Only Spanish", "French and a little English", "French and Chinese"], "answer": "French and a little English"}
            ]
        },
        "writing": {"prompt": "Écris trois phrases pour te présenter : ton prénom, ton pays et ton métier.", "min_words": 15},
        "speaking": {"prompt": "Présente-toi à ton interlocuteur en quatre phrases.", "min_words": 12}
    },
    {
        "id": "a1-daily-routine",
        "level": "A1",
        "theme": "Vie quotidienne",
        "title": "Parler de sa routine",
        "reading": {
            "text": "I get up at seven o'clock. I have breakfast with my family. I go to work by bus. In the evening, I watch a film and I go to bed at ten.",
            "vocabulary": [
                {"term": "get up", "translation": "se lever"},
                {"term": "breakfast", "translation": "petit-déjeuner"},
                {"term": "by bus", "translation": "en bus"},
                {"term": "evening", "translation": "soir"}
            ],
            "questions": [
                {"id": "q1", "prompt": "What time does the person get up?", "options": ["At seven", "At ten", "At nine"], "answer": "At seven"},
                {"id": "q2", "prompt": "How does the person go to work?", "options": ["By train", "By bus", "On foot"], "answer": "By bus"},
                {"id": "q3", "prompt": "What does the person do in the evening?", "options": ["Watch a film", "Play sport", "Work late"], "answer": "Watch a film"}
            ]
        },
        "writing": {"prompt": "Décris ta routine en trois phrases avec des horaires.", "min_words": 18},
        "speaking": {"prompt": "Raconte ta journée typique en quatre phrases.", "min_words": 15}
    },
    {
        "id": "a2-prepare-trip",
        "level": "A2",
        "theme": "Voyages",
        "title": "Préparer un voyage",
        "reading": {
            "text": "Last summer, I went to London with my friends. We booked a hotel near the station. It rained a lot, but we visited the museums. I took many photos and I bought a gift for my sister.",
            "vocabulary": [
                {"term": "booked", "translation": "réservé"},
                {"term": "near", "translation": "près de"},
                {"term": "visited", "translation": "a visité"},
                {"term": "gift", "translation": "cadeau"}
            ],
            "questions": [
                {"id": "q1", "prompt": "Where did the person go?", "options": ["Paris", "London", "Rome"], "answer": "London"},
                {"id": "q2", "prompt": "What was the hotel like?", "options": ["Near the station", "Far from the city", "Next to a museum"], "answer": "Near the station"},
                {"id": "q3", "prompt": "What did the person buy?", "options": ["A photo", "A gift", "A ticket"], "answer": "A gift"}
            ]
        },
        "writing": {"prompt": "Raconte un voyage passé en quatre phrases avec des détails.", "min_words": 40},
        "speaking": {"prompt": "Parle d'un voyage récent à ton partenaire en cinq phrases.", "min_words": 35}
    },
    {
        "id": "a2-work-schedule",
        "level": "A2",
        "theme": "Travail et entreprise",
        "title": "Parler de son emploi du temps",
        "reading": {
            "text": "My working day starts at nine. I answer emails and I prepare reports. At lunchtime, I often meet my colleague. I finish at five and I sometimes play sport after work.",
            "vocabulary": [
                {"term": "answer emails", "translation": "répondre aux e-mails"},
                {"term": "report", "translation": "rapport"},
                {"term": "colleague", "translation": "collègue"},
                {"term": "sometimes", "translation": "parfois"}
            ],
            "questions": [
                {"id": "q1", "prompt": "What time does the working day start?", "options": ["At eight", "At nine", "At five"], "answer": "At nine"},
                {"id": "q2", "prompt": "What does the person prepare?", "options": ["Reports", "Dinner", "A presentation only"], "answer": "Reports"},
                {"id": "q3", "prompt": "What does the person sometimes do after work?", "options": ["Play sport", "Go to bed", "Answer emails"], "answer": "Play sport"}
            ]
        },
        "writing": {"prompt": "Décris ta journée de travail en quatre phrases.", "min_words": 45},
        "speaking": {"prompt": "Explique ta journée de travail en cinq phrases.", "min_words": 40}
    },
    {
        "id": "b1-social-networks",
        "level": "B1",
        "theme": "Technologie",
        "title": "Les réseaux sociaux",
        "reading": {
            "text": "Social networks help people stay in touch, but they can also create problems. Many teenagers spend hours looking at their phones. In my opinion, we should use them carefully. A good rule is to switch off notifications during study time.",
            "vocabulary": [
                {"term": "stay in touch", "translation": "rester en contact"},
                {"term": "create problems", "translation": "créer des problèmes"},
                {"term": "carefully", "translation": "avec prudence"},
                {"term": "notifications", "translation": "notifications"}
            ],
            "questions": [
                {"id": "q1", "prompt": "What is the main idea of the text?", "options": ["Social networks are always bad", "Social networks are useful but need limits", "Phones are the only problem"], "answer": "Social networks are useful but need limits"},
                {"id": "q2", "prompt": "What does the author recommend?", "options": ["Use phones all day", "Switch off notifications while studying", "Avoid all technology"], "answer": "Switch off notifications while studying"},
                {"id": "q3", "prompt": "Who spends hours looking at their phones?", "options": ["Many teenagers", "Only teachers", "Nobody"], "answer": "Many teenagers"}
            ]
        },
        "writing": {"prompt": "Rédige un paragraphe sur les avantages et les limites des réseaux sociaux.", "min_words": 80},
        "speaking": {"prompt": "Donne ton avis sur les réseaux sociaux en six phrases.", "min_words": 70}
    },
    {
        "id": "b1-protect-planet",
        "level": "B1",
        "theme": "Environnement",
        "title": "Protéger la planète",
        "reading": {
            "text": "Protecting the environment is no longer a choice. Small actions can make a difference: reuse a bag, save water and choose public transport. However, individual efforts must be supported by strong laws. Everyone has a role to play.",
            "vocabulary": [
                {"term": "make a difference", "translation": "faire la différence"},
                {"term": "reuse", "translation": "réutiliser"},
                {"term": "public transport", "translation": "transports en commun"},
                {"term": "role", "translation": "rôle"}
            ],
            "questions": [
                {"id": "q1", "prompt": "What does the author say about individual actions?", "options": ["They are useless", "They can help", "They replace laws"], "answer": "They can help"},
                {"id": "q2", "prompt": "What must support individual efforts?", "options": ["Strong laws", "More advertisements", "Fewer schools"], "answer": "Strong laws"},
                {"id": "q3", "prompt": "Who has a role to play?", "options": ["Only governments", "Everyone", "Only scientists"], "answer": "Everyone"}
            ]
        },
        "writing": {"prompt": "Explique pourquoi la protection de l'environnement est importante.", "min_words": 85},
        "speaking": {"prompt": "Discute des actions que tu peux faire pour la planète en six phrases.", "min_words": 75}
    },
    {
        "id": "b2-remote-work",
        "level": "B2",
        "theme": "Travail et entreprise",
        "title": "Le télétravail",
        "reading": {
            "text": "Remote work offers employees greater flexibility and can reduce commuting time. However, it may also blur the boundary between professional and personal life. Companies therefore need clear expectations, regular communication and practical rules. The success of remote work depends less on the location than on the quality of collaboration.",
            "vocabulary": [
                {"term": "flexibility", "translation": "flexibilité"},
                {"term": "commuting", "translation": "trajets domicile-travail"},
                {"term": "blur", "translation": "estomper"},
                {"term": "collaboration", "translation": "collaboration"}
            ],
            "questions": [
                {"id": "q1", "prompt": "What is one advantage mentioned?", "options": ["More commuting", "Greater flexibility", "Less communication"], "answer": "Greater flexibility"},
                {"id": "q2", "prompt": "What risk does remote work create?", "options": ["It increases office costs only", "It can blur personal and professional boundaries", "It removes all communication"], "answer": "It can blur personal and professional boundaries"},
                {"id": "q3", "prompt": "What does the author consider essential?", "options": ["Working from any country", "Clear expectations and communication", "Avoiding all meetings"], "answer": "Clear expectations and communication"}
            ]
        },
        "writing": {"prompt": "Rédige un texte nuancé sur les avantages et les inconvénients du télétravail.", "min_words": 120},
        "speaking": {"prompt": "Débat de la question du télétravail avec ton interlocuteur en huit phrases.", "min_words": 110}
    },
    {
        "id": "b2-understand-news",
        "level": "B2",
        "theme": "Actualités",
        "title": "Comprendre une actualité",
        "reading": {
            "text": "A new report suggests that renewable energy could become the main source of electricity within twenty years. Supporters welcome the forecast, while critics point to the cost of infrastructure. The article does not predict a single outcome; it highlights the uncertainty surrounding investment decisions.",
            "vocabulary": [
                {"term": "suggests", "translation": "suggère"},
                {"term": "forecast", "translation": "prévision"},
                {"term": "infrastructure", "translation": "infrastructure"},
                {"term": "uncertainty", "translation": "incertitude"}
            ],
            "questions": [
                {"id": "q1", "prompt": "What does the report suggest?", "options": ["Coal will disappear tomorrow", "Renewable energy could become dominant", "Electricity prices will not change"], "answer": "Renewable energy could become dominant"},
                {"id": "q2", "prompt": "Why do critics disagree?", "options": ["They dislike reports", "They point to infrastructure costs", "They support coal only"], "answer": "They point to infrastructure costs"},
                {"id": "q3", "prompt": "What is the article's attitude?", "options": ["Certain and predictive", "Balanced and cautious", "Completely negative"], "answer": "Balanced and cautious"}
            ]
        },
        "writing": {"prompt": "Résume l'article en distinguant les faits, les opinions et les incertitudes.", "min_words": 125},
        "speaking": {"prompt": "Commente cette actualité en répondant aux objections de ton interlocuteur.", "min_words": 115}
    },
    {
        "id": "c1-future-education",
        "level": "C1",
        "theme": "Culture",
        "title": "L’avenir de l’éducation",
        "reading": {
            "text": "The future of education will not be determined by technology alone. While adaptive platforms can personalise learning, they cannot replace the encouragement of a thoughtful teacher. Indeed, effective institutions must integrate digital tools with meaningful human interaction, rigorous assessment and a tolerance for productive failure. The central challenge is therefore not merely access to content, but the design of experiences that foster autonomy and critical judgement.",
            "vocabulary": [
                {"term": "nevertheless", "translation": "cependant"},
                {"term": "foster", "translation": "favoriser"},
                {"term": "autonomy", "translation": "autonomie"},
                {"term": "critical judgement", "translation": "esprit critique"}
            ],
            "questions": [
                {"id": "q1", "prompt": "What does the author say about technology?", "options": ["It is sufficient by itself", "It is insufficient without human interaction", "It should be abandoned"], "answer": "It is insufficient without human interaction"},
                {"id": "q2", "prompt": "What is the central challenge?", "options": ["Producing more content", "Designing experiences that foster autonomy", "Replacing teachers"], "answer": "Designing experiences that foster autonomy"},
                {"id": "q3", "prompt": "How does the author treat productive failure?", "options": ["As something to tolerate", "As a reason to avoid assessment", "As irrelevant"], "answer": "As something to tolerate"}
            ]
        },
        "writing": {"prompt": "Rédige un essai nuancé sur le rôle de la technologie et de l’humain dans l’éducation.", "min_words": 180},
        "speaking": {"prompt": "Défends une thèse complexe sur l’éducation en répondant aux nuances de ton interlocuteur.", "min_words": 170}
    },
    {
        "id": "c1-climate-policy",
        "level": "C1",
        "theme": "Environnement",
        "title": "La politique climatique",
        "reading": {
            "text": "Climate policy remains contested because its costs and benefits are distributed unevenly. Although technological innovation offers promising pathways, implementation depends on political legitimacy as much as economic efficiency. A durable strategy must therefore combine credible targets, social equity and international cooperation, while allowing societies to adapt their priorities over time.",
            "vocabulary": [
                {"term": "contested", "translation": "contesté"},
                {"term": "unevenly", "translation": "de manière inégale"},
                {"term": "legitimacy", "translation": "légitimité"},
                {"term": "durable", "translation": "durable"}
            ],
            "questions": [
                {"id": "q1", "prompt": "Why is climate policy contested?", "options": ["Because costs and benefits are unevenly distributed", "Because scientists disagree on every fact", "Because technology is useless"], "answer": "Because costs and benefits are unevenly distributed"},
                {"id": "q2", "prompt": "What does implementation depend on?", "options": ["Political legitimacy and efficiency", "Only short-term profits", "The absence of cooperation"], "answer": "Political legitimacy and efficiency"},
                {"id": "q3", "prompt": "What does a durable strategy require?", "options": ["Fixed priorities only", "Targets, equity and cooperation", "Isolation from other countries"], "answer": "Targets, equity and cooperation"}
            ]
        },
        "writing": {"prompt": "Analyse les tensions entre efficacité économique, équité sociale et action climatique.", "min_words": 190},
        "speaking": {"prompt": "Mène un débat argumenté sur la politique climatique en douze phrases.", "min_words": 180}
    }
]

PLACEMENT_QUESTIONS = [
    {"id": "p-read-a1", "skill": "reading", "level": "A1", "prompt": "Tom is a student. He lives in Lyon. Where does Tom live?", "options": ["Lyon", "Paris", "Rome"], "answer": "Lyon"},
    {"id": "p-read-a2", "skill": "reading", "level": "A2", "prompt": "We booked a hotel near the station. What did we do?", "options": ["We booked a hotel", "We bought a car", "We moved house"], "answer": "We booked a hotel"},
    {"id": "p-read-b1", "skill": "reading", "level": "B1", "prompt": "Social networks can create problems, but they also help people stay in touch. What is the main idea?", "options": ["They are useful but need limits", "They are always harmful", "They replace real conversations"], "answer": "They are useful but need limits"},
    {"id": "p-read-b2", "skill": "reading", "level": "B2", "prompt": "Remote work offers flexibility, although clear communication remains necessary. What is the author's attitude?", "options": ["Entirely negative", "Balanced and cautious", "Completely enthusiastic"], "answer": "Balanced and cautious"},
    {"id": "p-read-c1", "skill": "reading", "level": "C1", "prompt": "Technology alone cannot determine the future of education; human interaction remains essential. What is the author's conclusion?", "options": ["Technology is useless", "Human interaction remains essential", "Assessment is unnecessary"], "answer": "Human interaction remains essential"},
    {"id": "p-write-a1", "skill": "writing", "level": "A1", "prompt": "Quel mot signifie “hello” ?", "options": ["Hello", "Goodbye", "Thanks"], "answer": "Hello"},
    {"id": "p-write-a2", "skill": "writing", "level": "A2", "prompt": "Choisis la forme correcte : She ___ to school every day.", "options": ["go", "goes", "going"], "answer": "goes"},
    {"id": "p-write-b1", "skill": "writing", "level": "B1", "prompt": "Écris une phrase avec “if” pour formuler une hypothèse.", "kind": "text", "min_words": 8},
    {"id": "p-write-b2", "skill": "writing", "level": "B2", "prompt": "Rédige trois phrases nuancées sur les réseaux sociaux.", "kind": "text", "min_words": 30},
    {"id": "p-write-c1", "skill": "writing", "level": "C1", "prompt": "Rédige un paragraphe argumenté sur l’avenir de l’éducation.", "kind": "text", "min_words": 70},
    {"id": "p-speak-a1", "skill": "speaking", "level": "A1", "prompt": "Écoute : “What is your name?” Quelle réponse convient ?", "audio": "What is your name?", "options": ["My name is Tom", "I am five years old", "I live in Paris"], "answer": "My name is Tom"},
    {"id": "p-speak-a2", "skill": "speaking", "level": "A2", "prompt": "Écoute : “Where did you go last summer?” Quelle réponse est correcte ?", "audio": "Where did you go last summer?", "options": ["I went to London", "I go to London every day", "I am going to London now"], "answer": "I went to London"},
    {"id": "p-speak-b1", "skill": "speaking", "level": "B1", "prompt": "Parle de ta routine quotidienne en quatre phrases.", "kind": "text", "min_words": 25},
    {"id": "p-speak-b2", "skill": "speaking", "level": "B2", "prompt": "Donne ton avis sur le télétravail en cinq phrases.", "kind": "text", "min_words": 45},
    {"id": "p-speak-c1", "skill": "speaking", "level": "C1", "prompt": "Discute de la politique climatique en six phrases argumentées.", "kind": "text", "min_words": 80}
]


def get_lesson(lesson_id):
    return next((lesson for lesson in LESSONS if lesson["id"] == lesson_id), None)


def get_placement_question(question_id):
    return next((question for question in PLACEMENT_QUESTIONS if question["id"] == question_id), None)
