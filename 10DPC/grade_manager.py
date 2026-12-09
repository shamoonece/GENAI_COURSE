print("Welcome to Student Grade Manager Program")
students = {}


def get_grade(mark):
    if mark >= 90 and mark <= 100:
        return 'A'
    elif mark >= 80 and mark <= 89:
        return 'B'
    elif mark >= 70 and mark <= 79:
        return 'C'
    elif mark >= 60 and mark <= 69:
        return 'D'
    else:
        return 'E'


def add_student():
    valid = True
    while valid:
        name = input("Enter the student Name to proceed with adding mark or type Q to Quit the program : ").strip()
        if name.lower() != 'q':
            try:
                mark = int(input(F"Enter {name}'s mark: "))
                if mark > 100:
                    print("Invalid Mark, Enter a valid mark")
                else:
                    students[name] = mark
            except ValueError as e:
                print(f"Error: {e}")         
        elif name.lower() == 'q':
            print("Thank You")
            valid = False


add_student()

print(f"{'Name':<15}{'Mark':<8}{'Grade'}")
try:
    for name, marks in students.items():
        print(f"{name:<15}{marks:<8}{get_grade(marks)}")
        
        
    values = list(students.values())
    average = sum(values)/len(values)
    print(f"Average: {average:.1f}     Highest{max(values):.0f}     Lowest:{min(values):.0f}")
except ValueError as e:
    print(f"Error: {e}")
