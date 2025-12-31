import pandas as pd
import plotly.express as px
import os
import textwrap

# ==========================================
# 1. Configuration and Definitions
# ==========================================
knowledge_order = ['Factual', 'Conceptual', 'Procedural', 'Metacognitive']
process_order = ['remembering', 'understanding', 'applying', 'analyzing', 'evaluating', 'creating']
icap_order = ['P', 'A', 'C', 'I'] 

# ==========================================
# 2. Read Data
# ==========================================
file_name = 'Copy of Code Papers.csv'

if not os.path.exists(file_name):
    print(f"Error: File '{file_name}' not found")
    df = pd.DataFrame()
else:
    print(f"Reading: {file_name}")
    try:
        df = pd.read_csv(file_name)
    except UnicodeDecodeError:
        df = pd.read_csv(file_name, encoding='ISO-8859-1')

if not df.empty:
    df.columns = df.columns.str.strip()

# ==========================================
# 3. Auto-wrapping Function
# ==========================================
def format_long_text(text, width=50):
    text = str(text)
    wrapped = textwrap.fill(text, width=width)
    return wrapped.replace('\n', '<br>')

# ==========================================
# 4. Data Processing
# ==========================================
def parse_rbt_column(col_name):
    if not col_name.startswith('RBT'): return None, None
    content = col_name[3:] 
    found_knowledge = next((k for k in knowledge_order if content.startswith(k)), None)
    if not found_knowledge: return None, None
    remainder = content[len(found_knowledge):]
    return (found_knowledge, remainder) if remainder in process_order else (None, None)

def is_cell_true(val):
    s = str(val).strip().upper()
    return s == 'TRUE' or s == '1' or val is True

plot_data = []

if not df.empty:
    for idx, row in df.iterrows():
        p_num = row.get('Paper Number', 'Unknown')
        src = row.get('Source', 'Unknown')
        icap = row.get('ICAP framework', 'Unknown')
        
        raw_label = f"#{p_num} {src}"
        formatted_label = format_long_text(raw_label, width=60)
        
        for col in df.columns:
            k, p = parse_rbt_column(col)
            if k and p and is_cell_true(row[col]):
                plot_data.append({
                    'Paper': formatted_label,
                    'ICAP': icap,
                    'Knowledge': k,
                    'Process': p,
                    'Count': 1
                })

df_plot = pd.DataFrame(plot_data)

if df_plot.empty:
    print("No data extracted.")
else:
    # Aggregate data
    df_agg = df_plot.groupby(['ICAP', 'Knowledge', 'Process']).agg({
        'Paper': lambda x: '<br>──────────────<br>'.join(x),
        'Count': 'sum'
    }).reset_index()

    # ==========================================
    # 5. Visualization Drawing
    # ==========================================
    fig = px.scatter_3d(
        df_agg,
        x='Process', y='Knowledge', z='ICAP',
        size='Count',
        color='ICAP',
        category_orders={'Process': process_order, 'Knowledge': knowledge_order, 'ICAP': icap_order},
        title="3D Visualization: RBT x ICAP",
        opacity=0.9,
        color_discrete_map={'I': '#EF553B', 'C': '#00CC96', 'A': '#AB63FA', 'P': '#636EFA'},
        
        # [Key Fix 1]: Pass Paper column directly to custom_data
        # This allows Plotly to handle alignment automatically
        custom_data=['Paper'] 
    )

    fig.update_traces(
        marker=dict(line=dict(width=1, color='white')),
        hovertemplate=(
            "<b>%{marker.size} Papers</b><br>" +
            "<span style='font-size:10px; opacity:0.7'>%{y} - %{x}</span><br>" +
            "<br><b>Paper List:</b><br>%{customdata[0]}<extra></extra>"
        )
    )

    fig.update_layout(
        height=800,
        margin=dict(l=0, r=0, b=0, t=40),
        hoverlabel=dict(
            bgcolor="rgba(0, 0, 0, 0.85)", 
            font_size=11,                  
            font_family="Arial",
            font_color="white",
            align="left"                   
        ),
        scene=dict(
            xaxis_title='Process',
            yaxis_title='Knowledge',
            zaxis_title='ICAP',
            xaxis=dict(tickfont=dict(size=10)),
            yaxis=dict(tickfont=dict(size=10)),
            zaxis=dict(tickfont=dict(size=11)),
        )
    )

    output_file = "RBT_ICAP_Fixed_Data.html"
    fig.write_html(output_file, include_plotlyjs='cdn')
    
    print(f"Success! Generated chart: {output_file}")
    
    fig.show()