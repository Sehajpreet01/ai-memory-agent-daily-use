import json
from datetime import datetime
from rapidfuzz import fuzz

class MemoryAgent:

    def __init__(self, file_name="memory.json"):
        self.file_name = file_name


    def load_memory(self):
        try:
            with open(self.file_name, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return []


    def save_memory(self, data):
        with open(self.file_name, "w") as f:
            json.dump(data, f, indent=2)

    def normalize(self, text):
        return text.strip().lower()


    def add_entry(self):
        parent = self.normalize(input("Enter parent topic: "))
        child = self.normalize(input("Enter child topic: "))
        progress = input("Where did you stop: ").strip()
        date = datetime.now().strftime("%d-%m-%Y")

        data = self.load_memory()

        updated = False

        for entry in data:
            if (
                fuzz.ratio(entry["parent_topic"], parent) > 90 and
                fuzz.ratio(entry["child_topic"], child) > 85
            ):
                # move old to history
                self.save_history(entry.copy())

                # update existing
                entry["progress"] = progress
                entry["date"] = date

                updated = True
                break

        if not updated:
            data.append({
                "parent_topic": parent,
                "child_topic": child,
                "progress": progress,
                "date": date
            })

        self.save_memory(data)
        print("Entry saved (updated if existed)")

    def save_history(self, entry):
        try:
            with open("history.json", "r") as f:
                history = json.load(f)
        except FileNotFoundError:
            history = []

        history.append(entry)

        with open("history.json", "w") as f:
            json.dump(history, f, indent=2)


    def search_memory(self, query):
        data = self.load_memory()

        for entry in data:
            if query.lower() == entry["child_topic"].lower():
                return [entry]

        results = []
        for entry in data:
            if query.lower() in entry["child_topic"].lower():
                results.append(entry)

        return results[:2]

    def display_results(self, results):
        if not results:
            print("No data found")
            return

        for r in results:
            print(f"""
Parent: {r['parent_topic']}
Child: {r['child_topic']}
Progress: {r['progress']}
Date: {r['date']}
""")


    def run(self):
        while True:
            print("\n1. Add Entry")
            print("2. Search")
            print("3. Exit")

            choice = input("Choose: ")

            if choice == "1":
                self.add_entry()

            elif choice == "2":
                query = input("Enter topic: ")
                results = self.search_memory(query)
                self.display_results(results)

            elif choice == "3":
                break


if __name__ == "__main__":
    agent = MemoryAgent()
    agent.run()