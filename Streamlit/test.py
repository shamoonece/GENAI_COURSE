import streamlit as st

st.title("This is my first Streamlit application")
st.write("Welcome to Social Eagle")

name = st.text_input("Enter your name")
st.write(f"Welcome Mr. {name}")

age = st.number_input("Enter your Age")
st.write(f"Age {age} is eligible")

if st.button("Enter"):
    st.write("Code Green, Button is pressed")

number = st.slider("Pick a number", 0, 1000)
st.write("You picked", number)

city = st.selectbox("Choose your city", ["Chennai", "Coimbatore", "Bangalore", "Tiruppur"])
st.write(f"Your city is {city}")

agree = st.checkbox("I agree to the terms and conditions")
if agree:
    st.write("Thanks for agreeing")


st.success("Success message")
st.info("Info message")
st.warning("Warning message")
st.error("Error message")