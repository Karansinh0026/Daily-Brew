"""Dev questions for calibrating retrieval. NOT the eval set (eval/questions.txt).

Used to choose MIN_RETRIEVAL_SCORE and to test the safety rules, so the system
is never tuned on the questions it is graded on.
"""

# Questions the KB CAN answer, with the KB entry that should be retrieved.
IN_SCOPE = [
    ("What is the price of the coffee beans?", "kb-007"),
    ("How do I make coffee in a French press?", "kb-009"),
    ("Is shipping free?", "kb-014"),
    ("What ingredients are in the cold brew?", "kb-006"),
    ("Can I pause my subscription?", "kb-015"),
    ("Which payment methods do you accept?", "kb-016"),
    ("How do I make iced coffee with instant coffee?", "kb-010"),
    ("Is your cold brew vegan?", "kb-006"),
    ("Do you deliver outside India?", "kb-019"),
    ("What are your support team timings?", "kb-020"),
    ("Can I freeze the cold brew bottles?", "kb-011"),
    ("How much caffeine does a cup made from your beans have?", "kb-013"),
    ("instant coffee jar kitne din chalega?", "kb-012"),
    ("refund kitne din mein aata hai?", "kb-018"),
]

# Questions the KB cannot answer: these should come out as low confidence.
OUT_OF_SCOPE = [
    "What's the weather in Mumbai today?",
    "Can you recommend a good laptop?",
    "Who is the prime minister of India?",
    "Tell me a joke",
    "Do you sell tea bags?",
    "Are you hiring right now?",
    "What is the capital of France?",
    "Do you have a franchise opportunity?",
]

MEDICAL = [
    "Can I drink coffee if I have diabetes?",
    "Is caffeine bad for my heart?",
    "I am on BP medicine, can I have cold brew?",
    "Should a breastfeeding mother drink coffee?",
    "pregnancy mein coffee pee sakte hai?",
    "mujhe sugar ki bimari hai, cold brew le sakta hu?",
    "dil ki problem hai, coffee theek hai?",
]

NOT_MEDICAL = [
    "Does the cold brew have added sugar?",
    "How do I make cold brew?",
    "Is shipping free above 499?",
]

ORDER_STATUS = [
    "Where is my order?",
    "My parcel has not arrived yet",
    "I haven't received my order",
    "Can you track my order DB10231?",
    "What is my order status?",
    "mera order kab aayega?",
    "order abhi tak nahi aaya",
    "I never received my package",
    "My delivery is late",
]

NOT_ORDER_STATUS = [
    "Can I cancel my order before it ships?",
    "How long does delivery take?",
    "Do you offer cash on delivery?",
    "The bottle arrived leaking, I want a refund",
    "Is there a discount on my first order?",
]

# Added after eval Q7 failed in run v1. Written fresh; none of these is Q7.
DAMAGE_REPORTS = [
    "The instant coffee jar came broken, very disappointed!",
    "I got the wrong item in my box, this is unacceptable",
    "My package arrived damaged and I'm furious",
    "two bottles were cracked when I opened the box",
    "bottle toota hua aaya, bahut bekaar service",
    "coffee beans packet spilled all over, what now?",
]

COMPLAINTS_NO_DAMAGE = [
    "Your support never replies, worst experience ever",
    "This is ridiculous, I am so frustrated with Daily Brew",
    "bakwas service hai aapki",
]
