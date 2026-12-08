import streamlit as st
from snowflake.snowpark.functions import col
import requests
import pandas as pd

# Connect to Snowflake
cnx = st.connection("snowflake")
session = cnx.session()

# App Title
st.title("Customize Your Smoothie! 🥤")
st.write("Choose the fruits you want in your custom Smoothie!")

# Customer Name Input
name_on_order = st.text_input("Name on Smoothie:")
st.write("The name on your Smoothie will be:", name_on_order)

# Fetch both FRUIT_NAME and SEARCH_ON columns from Snowflake
my_dataframe = session.table(
    "SMOOTHIES.PUBLIC.FRUIT_OPTIONS"
).select(col("FRUIT_NAME"), col("SEARCH_ON"))

# Convert the Snowpark Dataframe to a Pandas Dataframe so we can use the LOC function
pd_df = my_dataframe.to_pandas()

# Select up to 5 ingredients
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
        search_on = pd_df.loc[pd_df["FRUIT_NAME"] == fruit_chosen, "SEARCH_ON"].iloc[0]
        st.write("The search value for ", fruit_chosen, " is ", search_on, ".")

        # Display Nutrition Information from SmoothieFroot API
        st.subheader(fruit_chosen + " Nutrition Information")
        smoothiefroot_response = requests.get("https://my.smoothiefroot.com/api/fruit/" + str(search_on))



        sf_df = st.dataframe(data=smoothiefroot_response.json(), use_container_width=True)

    # Submit Order Button
    time_to_insert = st.button("Submit Order")

    if time_to_insert:
        if name_on_order.strip():
            safe_name = name_on_order.strip().replace("'", "''")
            my_insert_stmt = f"""
                INSERT INTO SMOOTHIES.PUBLIC.ORDERS (INGREDIENTS, NAME_ON_ORDER)
                VALUES ('{ingredients_string}', '{safe_name}')
            """
            session.sql(my_insert_stmt).collect()
            st.success(f"Your Smoothie is ordered, {name_on_order}! ✅")
        else:
            st.warning("Please enter your name.")
