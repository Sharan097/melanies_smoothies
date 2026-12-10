import streamlit as st
import requests
import pandas as pd
from snowflake.snowpark.functions import col

st.title("🥤 Customize Your Smoothie! 🥤")
st.write("Choose the fruits you want in your custom Smoothie!")

name_on_order = st.text_input("Name on Smoothie:")

st.write(
    "The name on your Smoothie will be:",
    name_on_order
)

cnx = st.connection("snowflake")
session = cnx.session()

# Get both FRUIT_NAME and SEARCH_ON
my_dataframe = (
    session.table("SMOOTHIES.PUBLIC.FRUIT_OPTIONS")
    .select(
        col("FRUIT_NAME"),
        col("SEARCH_ON")
    )
)

# Convert Snowpark DataFrame to Pandas DataFrame
pd_df = my_dataframe.to_pandas()

ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    pd_df["FRUIT_NAME"].tolist(),
    max_selections=5
)

if ingredients_list:

    ingredients_string = ""

    for fruit_chosen in ingredients_list:

        ingredients_string += fruit_chosen + " "

        search_on = pd_df.loc[
            pd_df["FRUIT_NAME"] == fruit_chosen,
            "SEARCH_ON"
        ].iloc[0]

        st.write(
            "The search value for",
            fruit_chosen,
            "is",
            search_on
        )

        st.subheader(
            fruit_chosen + " Nutrition Information"
        )

        smoothiefroot_response = requests.get(
            "https://my.smoothiefroot.com/api/fruit/" + search_on
        )

        st.dataframe(
            data=smoothiefroot_response.json(),
            use_container_width=True
        )

    submit_order = st.button("Submit Order")

    if submit_order:

        if not name_on_order.strip():

            st.error(
                "Enter a name before submitting the order."
            )

        else:

            safe_name = name_on_order.replace("'", "''")
            safe_ingredients = ingredients_string.replace("'", "''")

            insert_statement = (
                "INSERT INTO SMOOTHIES.PUBLIC.ORDERS "
                "(INGREDIENTS, NAME_ON_ORDER) "
                f"VALUES ('{safe_ingredients}', '{safe_name}')"
            )

            session.sql(insert_statement).collect()

            st.success(
                "Your Smoothie is ordered, " + name_on_order + "!",
                icon="✅"
            )
