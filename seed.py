import time

from workflow import Event, process

names = [
    "Anika Rao",
    "Kabir Shah",
    "Meera Das",
    "Omar Khan",
    "Tara Sen",
    "Arjun Dev",
    "Zoya Kapoor",
    "Dev Roy",
    "Riya Jain",
    "Sam Patel",
    "Asha Gill",
    "Ira Bose",
]
examples = [
    "Owner need CRM ₹200000 ASAP",
    "Need website for the studio",
    "Student project",
    "Human agent please",
    "Want a chatbot",
    "Founder want app $6000 this month",
    "Need automation",
    "Just browsing",
    "Director need API $3000 urgent",
    "Need portal",
    "Complaint about an invoice",
    "Need CRM",
]
if __name__ == "__main__":
    for i, (name, msg) in enumerate(zip(names, examples)):
        process(
            Event(
                name=name,
                event="sample" + str(i),
                message=msg,
                email="sample" + str(i) + "@example.test",
                source="Website" if i % 3 == 0 else "Instagram",
            ),
            now=time.time() - i * 3100,
        )
