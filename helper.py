import numpy as np
import pandas as pd


# =========================================================
# MEDAL TALLY
# =========================================================

def fetch_medal_tally(df, year, country):

    medal_df = df.drop_duplicates(
        subset=[
            'Team', 'NOC', 'Games', 'Year',
            'City', 'Sport', 'Event', 'Medal'
        ]
    ).copy()

    if year == 'Overall' and country == 'Overall':
        temp_df = medal_df
        flag = 0

    elif year == 'Overall' and country != 'Overall':
        temp_df = medal_df[
            medal_df['region'] == country
        ]
        flag = 1

    elif year != 'Overall' and country == 'Overall':
        temp_df = medal_df[
            medal_df['Year'] == int(year)
        ]
        flag = 0

    else:
        temp_df = medal_df[
            (medal_df['Year'] == int(year)) &
            (medal_df['region'] == country)
        ]
        flag = 0

    if flag == 1:

        x = (
            temp_df
            .groupby('Year')[['Gold', 'Silver', 'Bronze']]
            .sum()
            .sort_index()
            .reset_index()
        )

    else:

        x = (
            temp_df
            .groupby('region')[['Gold', 'Silver', 'Bronze']]
            .sum()
            .sort_values('Gold', ascending=False)
            .reset_index()
        )

    x['total'] = (
        x['Gold'] +
        x['Silver'] +
        x['Bronze']
    )

    x['Gold'] = x['Gold'].astype(int)
    x['Silver'] = x['Silver'].astype(int)
    x['Bronze'] = x['Bronze'].astype(int)
    x['total'] = x['total'].astype(int)

    return x


# =========================================================
# COUNTRY AND YEAR LIST
# =========================================================

def country_year_list(df):

    years = df['Year'].dropna().unique().tolist()
    years.sort()
    years.insert(0, 'Overall')

    country = (
        df['region']
        .dropna()
        .unique()
        .tolist()
    )

    country.sort()
    country.insert(0, 'Overall')

    return years, country


# =========================================================
# DATA OVER TIME
# =========================================================

def data_over_time(df, col):

    data = (
        df
        .drop_duplicates(['Year', col])
        .groupby('Year')
        .size()
        .reset_index(name=col)
        .sort_values('Year')
    )

    data.rename(
        columns={'Year': 'Edition'},
        inplace=True
    )

    return data


# =========================================================
# MOST SUCCESSFUL ATHLETES
# =========================================================

def most_successful(df, sport):

    temp_df = df.dropna(
        subset=['Medal']
    ).copy()

    if sport != 'Overall':
        temp_df = temp_df[
            temp_df['Sport'] == sport
        ]

    medal_count = (
        temp_df['Name']
        .value_counts()
        .reset_index()
    )

    medal_count.columns = ['Name', 'Medals']

    medal_count = medal_count.head(15)

    x = medal_count.merge(
        df[['Name', 'Sport', 'region']],
        on='Name',
        how='left'
    )

    x = x[
        ['Name', 'Medals', 'Sport', 'region']
    ].drop_duplicates('Name')

    return x


# =========================================================
# YEAR-WISE MEDAL TALLY
# =========================================================

def yearwise_medal_tally(df, country):

    temp_df = df.dropna(
        subset=['Medal']
    ).copy()

    temp_df = temp_df.drop_duplicates(
        subset=[
            'Team', 'NOC', 'Games',
            'Year', 'City', 'Sport',
            'Event', 'Medal'
        ]
    )

    new_df = temp_df[
        temp_df['region'] == country
    ]

    result = (
        new_df
        .groupby('Year')
        .size()
        .reset_index(name='Medal')
    )

    return result


# =========================================================
# COUNTRY EVENT HEATMAP
# =========================================================

def country_event_heatmap(df, country):

    temp_df = df.dropna(
        subset=['Medal']
    ).copy()

    temp_df = temp_df.drop_duplicates(
        subset=[
            'Team', 'NOC', 'Games',
            'Year', 'City', 'Sport',
            'Event', 'Medal'
        ]
    )

    new_df = temp_df[
        temp_df['region'] == country
    ]

    result = (
        new_df
        .pivot_table(
            index='Sport',
            columns='Year',
            values='Medal',
            aggfunc='count'
        )
        .fillna(0)
    )

    return result


# =========================================================
# MOST SUCCESSFUL ATHLETES - COUNTRY
# =========================================================

def most_successful_countrywise(df, country):

    temp_df = df.dropna(
        subset=['Medal']
    ).copy()

    temp_df = temp_df[
        temp_df['region'] == country
    ]

    medal_count = (
        temp_df['Name']
        .value_counts()
        .reset_index()
    )

    medal_count.columns = ['Name', 'Medals']

    medal_count = medal_count.head(10)

    x = medal_count.merge(
        df[['Name', 'Sport']],
        on='Name',
        how='left'
    )

    x = x[
        ['Name', 'Medals', 'Sport']
    ].drop_duplicates('Name')

    return x


# =========================================================
# WEIGHT VS HEIGHT
# =========================================================

def weight_v_height(df, sport):

    athlete_df = df.drop_duplicates(
        subset=['Name', 'region']
    ).copy()

    athlete_df['Medal'] = (
        athlete_df['Medal']
        .fillna('No Medal')
    )

    athlete_df = athlete_df.dropna(
        subset=['Height', 'Weight']
    )

    if sport != 'Overall':

        return athlete_df[
            athlete_df['Sport'] == sport
        ]

    return athlete_df


# =========================================================
# MEN VS WOMEN
# =========================================================

def men_vs_women(df):

    athlete_df = df.drop_duplicates(
        subset=['Name', 'region']
    ).copy()

    men = (
        athlete_df[
            athlete_df['Sex'] == 'M'
        ]
        .groupby('Year')
        .size()
        .reset_index(name='Male')
    )

    women = (
        athlete_df[
            athlete_df['Sex'] == 'F'
        ]
        .groupby('Year')
        .size()
        .reset_index(name='Female')
    )

    final = men.merge(
        women,
        on='Year',
        how='outer'
    )

    final = final.fillna(0)

    final['Male'] = final['Male'].astype(int)
    final['Female'] = final['Female'].astype(int)

    return final