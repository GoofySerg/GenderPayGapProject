import pandas as pd  # importing pandas so we can use it
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px

#This is the main file that will be used to clean the data and create the graphs
#It is also where I carried out the analysis of the data for the recommendations page

#reading the dataset

#Basic Requirement 1 (b)
df = pd.read_csv('Python/data.csv')


# List of unnecessary columns
columns_to_drop = ['STRUCTURE', 'STRUCTURE_ID', 'STRUCTURE_NAME', 'Time period', 
'Observation value', 'REF_AREA','MEASURE','Measure', 'Base period','BASE_PER','PRICE_BASE', 'Price base', 'Sex', 'SEX', 'UNIT_MULT','OBS_STATUS', 'Unit multiplier', 'Decimals', 'ACTION', 'UNIT_MEASURE', 'Unit of measure','Observation status', 'PAY_PERIOD', 'Pay period', 'AGGREGATION_OPERATION'
,'DECIMALS']

#Drop the uneeded columns
df = df.drop(columns=columns_to_drop, errors='ignore')

# Rename columns for clarity
df = df.rename(columns={
    'Reference area': 'Country Name',
    'TIME_PERIOD': 'Year',
    'OBS_VALUE': 'Gender Pay Gap',
    'Aggregation operation': 'Economic position'
})


df['Economic position'] = df['Economic position'].replace('Median', 'Decile 5')

#a variable for the path of my cleaned dataset
cleaned_file_path = "Python/cleaned_dataset.csv"

    
# Fill missing values in 'Gender Pay Gap' with the country average
df['Gender Pay Gap'] = df.groupby('Country Name')['Gender Pay Gap'].transform(lambda x: x.fillna(x.mean()))


df = df.sort_values(['Country Name', 'Year', 'Economic position'])


# Reset the index to maintain a single DataFrame
df = df.reset_index(drop=True)

df['Gender Pay Gap'] = df['Gender Pay Gap'].round()
df = df[df['Country Name'] != 'European Union (27 countries)']
df = df[df['Country Name'] != 'European Union (19 countries) in OECD']


# Save the cleaned dataset to a new CSV file
df.to_csv(cleaned_file_path, index=False)


# Calculate the average 'Gender Pay Gap' for each country
country_avg = df.groupby('Country Name')['Gender Pay Gap'].mean()



# Filter for the year 2022        
data_2022 = df[df['Year'] == 2022]
     
# Create a dictionary mapping country names to hover information
hover_dict = {
    country: '<br>'.join(
        f"{row['Economic position']}: {row['Gender Pay Gap']}%"
        for _, row in group.iterrows()
    )
    for country, group in data_2022.groupby('Country Name')
}

# Aggregate to get an average gender pay gap for each country
aggregated_data = data_2022.groupby('Country Name', as_index=False)['Gender Pay Gap'].mean().round(2)

# Keep raw numeric column for the colour scale but create a formatted column for hover
aggregated_data['Gender Pay Gap Hover'] = aggregated_data['Gender Pay Gap'].astype(str) + '%'

# Ensure the hover dictionary is applied correctly
aggregated_data['Hover Info'] = aggregated_data['Country Name'].map(hover_dict)

fig3 = px.choropleth(
    aggregated_data,
    locations="Country Name",
    locationmode="country names",
    color="Gender Pay Gap",  
    hover_name="Country Name",
    hover_data={
        "Hover Info": True,  
        "Gender Pay Gap Hover": True,  # Show formatted version
        "Gender Pay Gap": False  # Hide raw numeric version
    },
    color_continuous_scale=["lightblue", "purple"],  
)

# Adjust layout to disable zooming and for full-width display
fig3.update_layout(
    geo=dict(
        showframe=False,
        showcoastlines=False,
        projection_scale=1,
        fitbounds="locations",
    ),
    dragmode=False,
    title_x=0.5,
    width=1400,
    height=700
)

agg_data = df.groupby('Country Name', as_index=False)['Gender Pay Gap'].mean().round(2)
print(agg_data.nsmallest(5, 'Gender Pay Gap'))

# Group by country and year, calculate average Gender Pay Gap
grouped_df = (
    df.groupby(['Country Name', 'Year'])['Gender Pay Gap'].mean().reset_index()
)



slopes = []

for country in grouped_df['Country Name'].unique():
    

    # Prepare the data for slope calculation
    x = grouped_df['Year'].values 
    y = grouped_df['Gender Pay Gap'].values  
    n = len(x)

    # Calculate the required sums
    sum_x = sum(x)
    sum_y = sum(y)
    sum_xy = sum(x * y)
    sum_x2 = sum(x ** 2)

    # Apply the formula for the slope
    slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
    
    # Append the slope to the list
    slopes.append(slope)

average_slope = sum(slopes) / len(slopes)

print(f"Average slope: {average_slope}")

    
# Create a line chart
fig = px.line(
    grouped_df,
    x='Year',
    y='Gender Pay Gap',
    color='Country Name',
    title='Average Gender Pay Gap by Country and Year',
    labels={
        'Year': 'Year',
        'Gender Pay Gap': 'Gender Pay Gap (%)',
        'Country Name': 'Country',
    },
)

# Customise chart aesthetics, label the graph
fig.update_layout(
    title=dict(x=0.5, font=dict(size=24, family='Arial, sans-serif')),
    legend_title=dict(text="Country", font=dict(size=16)),
    xaxis=dict(tickmode='linear', tickangle=-45, title_font=dict(size=16)),
    yaxis=dict(title_font=dict(size=16)),
    legend=dict(
        orientation='h',  # Horizontal legend
        yanchor='bottom',
        y=-0.3,  # Position below chart
        xanchor='center',
        x=0.5,
    ),
    template='plotly_white',  # Clean white theme
    width=1200,  # Wider chart
    height=700,  # Taller chart
)

dfDecile1 = df[df['Economic position'] == 'Decile 1'] # Filter for Decile 1
dfDecile2 = df[df['Economic position'] == 'Decile 5'] # Filter for Decile 2
dfDecile3 = df[df['Economic position'] == 'Decile 9'] # Filter for Decile 3

# Calculate the average gender pay gap for decile 1 for each country
average_pay_gap_decile_1 = dfDecile1.groupby('Country Name')['Gender Pay Gap'].mean().reset_index()

average_pay_gap_decile_5 = dfDecile2.groupby('Country Name')['Gender Pay Gap'].mean().reset_index()

average_pay_gap_decile_9 = dfDecile3.groupby('Country Name')['Gender Pay Gap'].mean().reset_index()

#This is for the recommendations page Adv Requirement 3
decile1_average = dfDecile1['Gender Pay Gap'].mean()
print(f"Mean Gender Pay Gap for Decile 1: {decile1_average}%")
decile5_average = dfDecile2['Gender Pay Gap'].mean()
print(f"Mean Gender Pay Gap for Decile 5: {decile5_average}%")
decile9_average = dfDecile3['Gender Pay Gap'].mean()
print(f"Mean Gender Pay Gap for Decile 9: {decile9_average}%")

# Convert the Series (grouped data) to a list of tuples (Country, Avg. Gender Pay Gap)
country_avg_tuples = list(country_avg.items())
top_5 = sorted(country_avg_tuples, key=lambda x: x[1], reverse=True)[:5]

# Print the results
for country, gap in top_5:
    print(f"{country}: {gap}%")

# Create a subplot grid with 3 rows and 1 column
fig4 = make_subplots(rows=3, cols=1, subplot_titles=["Decile 1", "Decile 5", "Decile 9"])
#first subplot
fig4.add_trace(
    go.Bar(
        x=average_pay_gap_decile_1["Country Name"],
        y=average_pay_gap_decile_1["Gender Pay Gap"],
        text=[f"{val:.2f}%" for val in average_pay_gap_decile_1["Gender Pay Gap"]],
        textposition="auto", 
        marker_color="blue",
        name="Decile 1"
    ),
    row=1, col=1
)
#second subplot
fig4.add_trace(
    go.Bar(
        x=average_pay_gap_decile_5["Country Name"],
        y=average_pay_gap_decile_5["Gender Pay Gap"],
        text=[f"{val:.2f}%" for val in average_pay_gap_decile_5["Gender Pay Gap"]],
        textposition="auto",  
        marker_color="red",
        name="Decile 5"
    ),
    row=2, col=1
)
#third subplot
fig4.add_trace(
    go.Bar(
        x=average_pay_gap_decile_9["Country Name"],
        y=average_pay_gap_decile_9["Gender Pay Gap"],
        text=[f"{val:.2f}%" for val in average_pay_gap_decile_9["Gender Pay Gap"]],
        textposition="auto",  
        marker_color="green",
        name="Decile 9"
    ),
    row=3, col=1
)
#make the y-axis to 2 decimal places
fig4.update_yaxes(tickformat=".2", row=1, col=1)
fig4.update_yaxes(tickformat=".2", row=2, col=1)
fig4.update_yaxes(tickformat=".2", row=3, col=1)
fig4.update_traces(texttemplate="%{text}", cliponaxis=False, textposition="outside")
# Update the layout to improve the aesthetics
fig4.update_layout(
    height=900,
    showlegend=False,
    yaxis1=dict(tickformat=".2"),  # Row 1 Y-axis
    yaxis2=dict(tickformat=".2"),  # Row 2 Y-axis
    yaxis3=dict(tickformat=".2")   # Row 3 Y-axis
)
# Update the bar colours for each decile
fig4.update_traces(marker=dict(color=["pink"] * len(average_pay_gap_decile_1)), row=1, col=1)
fig4.update_traces(marker=dict(color=["orange"] * len(average_pay_gap_decile_5)), row=2, col=1)
fig4.update_traces(marker=dict(color=["lightblue"] * len(average_pay_gap_decile_9)), row=3, col=1)

fig4.write_html("Website/gender_pay_gap_deciles.html")

# Export to an interactive HTML file
fig.write_html("Website/gender_pay_gap_chart.html")
fig3.write_html("Website/gender_pay_gap_map_2022.html")

print(average_pay_gap_decile_1["Gender Pay Gap"].head())  # Check first few values
