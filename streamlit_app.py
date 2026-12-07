
import streamlit as st

from snowflake.snowpark.functions import col
cnx=st.connection("snowflake")
session = cnx.session()

st.title("Customize Your Smoothie! 🥤")

name_on_order = st.text_input("Name on Smoothie:")

# Fetch fruit options
my_dataframe = session.table(
    "SMOOTHIES.PUBLIC.FRUIT_OPTIONS"
).select(col("FRUIT_NAME"))

# Convert Snowpark data into a Python list
fruit_rows = my_dataframe.collect()
fruit_list = [row["FRUIT_NAME"] for row in fruit_rows]

# Select ingredients
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_list,
    max_selections=5
)

if ingredients_list:
    ingredients_string = " ".join(ingredients_list)

    st.write("Selected ingredients:", ingredients_string)

    if st.button("Submit Order"):
        if name_on_order.strip():
            session.sql(
                """
                INSERT INTO SMOOTHIES.PUBLIC.ORDERS
                (INGREDIENTS, NAME_ON_ORDER)
                VALUES (?, ?)
                """,
                params=[ingredients_string, name_on_order]
            ).collect()

            st.success("Your Smoothie is ordered! ✅")
        else:
            st.warning("Please enter your name.")


import requests  
smoothiefroot_response = requests.get("https://my.smoothiefroot.com/api/fruit/watermelon")  
#st.text(smoothiefroot_response.json())
sf_df=st.dataframe(data=smoothiefroot_response.json(),use_container_width=True)
