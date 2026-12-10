import streamlit as st

st.title("BMI Calculator Application")
st.write("Enter your details to calculate you BMI status")
height = 0
weight = 0
weight = st.number_input("Enter your weight in KG's")
height = st.number_input("Enter you height in CM's")


if st.button("Calculate BMI"):
    if height == 0:
        st.write("Enter height")
    elif weight == 0:
        st.write("Enter weight")
    else:
        height = height / 100
        bmi = weight / (height * height)
        st.success(f"Your BMI is : {round(bmi,2)}")
        if bmi < 18.5:
            st.warning("You are underweight")
        elif bmi < 25:
            st.success("You have a normal weight")
        else:
            st.warning("You are overweight")
