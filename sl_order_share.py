"""
SL Ad Order Share Analysis

Computes the ratio of ad-attributed orders to total orders per day
using DIMENSION_DELIVERIES and FACT_ADS_SL_ATTRIBUTIONS.
"""

import os

import snowflake.connector
import pandas as pd


QUERY = """
SELECT
    dd.ACTIVE_DATE,
    COUNT(dd.DELIVERY_ID) AS total_orders,
    COUNT(sl.delivery_id) AS ad_orders,
    ad_orders / total_orders AS ad_order_share
FROM PRODDB.PUBLIC.DIMENSION_DELIVERIES dd
LEFT JOIN PRODDB.PUBLIC.FACT_DELIVERY_DISTANCES fdd
    ON dd.delivery_id = fdd.delivery_id
LEFT JOIN EDW.ADS.FACT_ADS_SL_ATTRIBUTIONS sl
    ON sl.DELIVERY_ID = dd.delivery_id
WHERE dd.ACTIVE_DATE >= CURRENT_DATE - 10
    AND dd.IS_FILTERED_CORE = TRUE
GROUP BY ALL
ORDER BY 1, 2
"""


def get_snowflake_connection():
    return snowflake.connector.connect(
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ.get("SNOWFLAKE_PASSWORD", ""),
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        authenticator=os.environ.get("SNOWFLAKE_AUTHENTICATOR", "externalbrowser"),
    )


def main():
    conn = get_snowflake_connection()
    try:
        df = pd.read_sql(QUERY, conn)
        print(df.to_string(index=False))
    finally:
        conn.close()


if __name__ == "__main__":
    main()
