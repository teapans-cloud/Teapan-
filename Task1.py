employees = [
    {"id": 1, "name": "Arun",    "department": "Sales",   "salary": 30000, "city": "Chennai"},
    {"id": 2, "name": "Priya",   "department": "HR",      "salary": 45000, "city": "Chennai"},
    {"id": 3, "name": "Rahul",   "department": "IT",      "salary": 60000, "city": "Bangalore"},
    {"id": 4, "name": "Divya",   "department": "IT",      "salary": 75000, "city": "Chennai"},
    {"id": 5, "name": "Karthik", "department": "Finance", "salary": 90000, "city": "Mumbai"},
    {"id": 6, "name": "Meena",   "department": "Sales",   "salary": 52000, "city": "Bangalore"},
    {"id": 7, "name": "Suresh",  "department": "IT",      "salary": 68000, "city": "Chennai"},
    {"id": 8, "name": "Anitha",  "department": "HR",      "salary": 48000, "city": "Mumbai"},
]

def bonus(salary, rate=0.1, *extras, **options):
    """Return salary * rate plus all extras; if options has 'cap', limit the result to it."""
    result = salary * rate + sum(extras)
    if "cap" in options:
        result = min(result, options["cap"])
    return result

class InvalidSalaryError(Exception):
    """Raised when an employee is created with a negative salary."""

    def __init__(self, salary):
        self.salary = salary
        super().__init__(f"Invalid salary: {salary}")


class Employee:
    def __init__(self, name, salary):
        if salary < 0:
            raise InvalidSalaryError(salary)
        self.name = name
        self.salary = salary

    def annual_salary(self):
        """Salary is monthly, so annual = 12 x monthly."""
        return self.salary * 12

    def get_details(self):
        return f"Employee: {self.name}, Monthly salary: {self.salary}"


class Manager(Employee):
    def __init__(self, name, salary, team_size):
        super().__init__(name, salary)     
        self.team_size = team_size

    def get_details(self):                 
        return f"Manager: {self.name}, Monthly salary: {self.salary}, Team size: {self.team_size}"


def main():
  
    print("--- bonus() ---")
    print("Default rate        :", bonus(50000))
    print("Custom rate + extras:", bonus(50000, 0.2, 1000, 500))
    print("With cap=4000       :", bonus(50000, 0.2, 1000, cap=4000))

    
    print("\n--- OOP ---")
    emp = Employee("Arun", 30000)
    mgr = Manager("Divya", 75000, 5)
    print(emp.get_details(), "| Annual:", emp.annual_salary())
    print(mgr.get_details(), "| Annual:", mgr.annual_salary())

   
    print("\n--- Comprehensions, map, lambda, filter ---")
    above_50k = [e["name"] for e in employees if e["salary"] > 50000]
    print("Above 50000:", above_50k)

    raised = list(map(lambda e: {**e, "salary": round(e["salary"] * 1.10)}, employees))
    print("After 10% raise:", [(e["name"], e["salary"]) for e in raised])

    chennai = list(filter(lambda e: e["city"] == "Chennai", employees))
    print("Chennai:", [e["name"] for e in chennai])

    print("\n--- Exception handling ---")
    try:
        Employee("Test", -500)
    except InvalidSalaryError as err:
        print("Error:", err)
    finally:
        print("Transaction finished")

    
    print("\n--- continue / break ---")
    salaries = [30000, 0, 45000, 60000, 0, 75000, 90000, 52000, 68000]   
    for s in salaries:
        if s == 0:
            print("Skipping salary 0")
            continue
        print("Processing salary:", s)
        if s > 85000:
            print(f"First salary above 85000 found ({s}) - stopping")
            break


if __name__ == "__main__":
    main()