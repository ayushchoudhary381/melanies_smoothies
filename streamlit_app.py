import streamlit as st
from snowflake.snowpark.functions import col
import requests
import pandas as pd

cnx = st.connection("snowflake")
session = cnx.session()

st.title("Customize Your Smoothie! 🥤")

name_on_order = st.text_input("Name on Smoothie:")

# Fetch both FRUIT_NAME and SEARCH_ON columns
my_dataframe = session.table(
    "SMOOTHIES.PUBLIC.FRUIT_OPTIONS"
).select(col("FRUIT_NAME"), col("SEARCH_ON"))

# Convert the Snowpark Dataframe to a Pandas Dataframe so we can use the LOC function
pd_df = my_dataframe.to_pandas()

# Select ingredients
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    my_dataframe,
    max_selections=5
)

if ingredients_list:
    ingredients_string = ""

    for fruit_chosen in ingredients_list:
        ingredients_string += fruit_chosen + " "

        # Look up the SEARCH_ON value for the chosen fruit
        search_on = pd_df.loc[pd_df['FRUIT_NAME'] == fruit_chosen, 'SEARCH_ON'].iloc[0]
        st.write('The search value for ', fruit_chosen, ' is ', search_on, '.')

        st.subheader(fruit_chosen + ' Nutrition Information')
        smoothiefroot_response = requests.get("https://smoothiefroot.com" + search_on)
        sf_df = st.dataframe(data=smoothiefroot_response.json(), use_container_width=True)

    st.write("Selected ingredients:", ingredients_string)

    if st.button("Submit Order"):
        if name_on_order.strip():
            safe_name = name_on_order.strip().replace("'", "''")
            my_insert_stmt = f"""
                INSERT INTO SMOOTHIES.PUBLIC.ORDERS (INGREDIENTS, NAME_ON_ORDER)
                VALUES ('{ingredients_string}', '{safe_name}')
            """
            session.sql(my_insert_stmt).collect()
            st.success("Your Smoothie is ordered! ✅")
        else:
            st.warning("Please enter your name.")

