import os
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
names += [
    "Neha Suri",
    "Ravi Shah",
    "Sara Ali",
    "Rehan Jain",
    "Priya Gill",
    "Kiran Singh",
    "Amar Bose",
    "Jas Roy",
    "Zain Shah",
    "Mira Sen",
    "Noor Sharma",
    "Esha Dev",
    "Aarav Das",
    "Nikhil Gupta",
    "Rohan Bali",
    "Avi Kaur",
]
examples += [
    "Founder need API $4000 urgent",
    "Need dashboard",
    "Job vacancy",
    "Need website",
    "Need CRM $5000",
    "Just browsing",
    "Owner want chatbot ₹40000 urgent",
    "Need app",
    "Owner need portal €3000 this month",
    "Student project",
    "Need CRM",
    "Can a human help?",
    "Buy followers",
    "Need website",
    "Founder need app $3000 urgent",
    "Need a quote for API",
]
if __name__ == "__main__":
    os.environ.pop("GOOGLE_CALENDAR_TOKEN", None)
    os.environ.pop("MODEL", None)
    now = time.time()
    ages = [0] * 5 + [1] * 6 + [2] * 3 + [3] * 5 + [4] * 2 + [5] * 4 + [6] * 3
    for i, (name, message) in enumerate(zip(names, examples)):
        at = now - ages[i] * 86400 - (i % 6) * 430 - 180
        lead = Event(
            name=name,
            event="sample" + str(i),
            message=message,
            email=f"sample{i}@example.test",
            source="Website" if i % 5 in (0, 3) else "Instagram",
        )
        process(lead, now=at)
        if i in (5, 12, 20):
            process(
                lead.model_copy(update={"event": f"confirm{i}", "message": "1"}),
                now=at + 40,
            )
