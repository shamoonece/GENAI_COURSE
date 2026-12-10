import streamlit as st

st.title("Student Grades")

if "students" not in st.session_state:
    st.session_state.students = []


def grade_for(mark):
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


with st.form("add_student"):
    name = st.text_input("Student name")
    mark = st.number_input("Mark", min_value=0, max_value=100, step=1)
    submitted = st.form_submit_button("Add student")

if submitted:
    if not name.strip():
        st.error("Enter a student name.")
    elif not 0 <= mark <= 100:
        st.error("Mark must be between 0 and 100.")
    else:
        st.session_state.students.append(
            {"Name": name.strip(), "Mark": mark, "Grade": grade_for(mark)}
        )
        st.rerun()

students = st.session_state.students

if students:
    st.subheader("Students")
    st.dataframe(students, hide_index=True, use_container_width=True)

    marks = [student["Mark"] for student in students]
    average = sum(marks) / len(marks)

    col1, col2, col3 = st.columns(3)
    col1.metric("Class average", f"{average:.2f}")
    col2.metric("Highest mark", max(marks))
    col3.metric("Lowest mark", min(marks))
else:
    st.info("No students have been added yet.")
    col1, col2, col3 = st.columns(3)
    col1.metric("Class average", "—")
    col2.metric("Highest mark", "—")
    col3.metric("Lowest mark", "—")