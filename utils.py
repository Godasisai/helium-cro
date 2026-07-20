import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

def create_category_scores_chart(category_scores):
    """Generates a styled horizontal bar chart for the CRO Category Scores."""
    categories = {
        "catalog": "Catalog Quality",
        "collections": "Collections Merchandising",
        "pdp": "Product Page (PDP) UX",
        "cart_checkout": "Cart & Checkout Flow",
        "trust_merchandising": "Trust & Navigation"
    }
    
    # Map raw keys to pretty display names
    labels = [categories.get(k, k.title()) for k in category_scores.keys()]
    scores = list(category_scores.values())
    
    # Color palette matching premium design (gradient teal-indigo feel)
    colors = []
    for s in scores:
        if s >= 80:
            colors.append('#00b4d8')  # Bright Teal (Good)
        elif s >= 60:
            colors.append('#f77f00')  # Warm Orange (Warning)
        else:
            colors.append('#d62828')  # Muted Red (Critical)
            
    fig = go.Figure(go.Bar(
        x=scores,
        y=labels,
        orientation='h',
        marker=dict(
            color=colors,
            line=dict(color='rgba(255, 255, 255, 0.2)', width=1)
        ),
        text=scores,
        textposition='inside',
        insidetextanchor='end',
        textfont=dict(color='white', size=13, family="Inter, Roboto, sans-serif"),
        hovertemplate='Category: %{y}<br>Score: %{x}/100<extra></extra>'
    ))
    
    fig.update_layout(
        xaxis=dict(
            range=[0, 100],
            gridcolor='rgba(0, 0, 0, 0.05)',
            zeroline=False,
            tickfont=dict(color='#64748b'),
            title="Score / 100"
        ),
        yaxis=dict(
            autorange="reversed",
            tickfont=dict(color='#334155', size=12, family="Inter, Roboto, sans-serif"),
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=20, r=20, t=10, b=20),
        height=280,
        showlegend=False
    )
    
    return fig

def create_impact_effort_matrix(opportunities):
    """Generates an Impact vs. Effort Scatter Plot Matrix to highlight Quick Wins."""
    if not opportunities:
        return None
        
    effort_map = {"Low": 1, "Medium": 2, "High": 3}
    impact_map = {"Low": 1, "Medium": 2, "High": 3}
    
    data = []
    for idx, opt in enumerate(opportunities):
        eff = opt.get("effort", "Medium")
        imp = opt.get("impact", "Medium")
        priority = opt.get("priority", "Medium")
        issue = opt.get("issue", "Recommendation")
        
        # Add slight random jitter (0.05-0.15) to prevent overlapping points
        jitter_x = random_jitter(-0.15, 0.15)
        jitter_y = random_jitter(-0.15, 0.15)
        
        data.append({
            "Issue": issue,
            "Effort": eff,
            "Impact": imp,
            "Effort_Num": effort_map.get(eff, 2) + jitter_x,
            "Impact_Num": impact_map.get(imp, 2) + jitter_y,
            "Priority": priority,
            "Confidence": f"{opt.get('confidence', 90)}%",
            "Number": idx + 1
        })
        
    df = pd.DataFrame(data)
    
    # Priority color mapping
    priority_colors = {
        "High": "#ff4b4b",   # Red
        "Medium": "#ffa41b", # Orange/Yellow
        "Low": "#00b4d8"     # Teal/Blue
    }
    
    fig = px.scatter(
        df,
        x="Effort_Num",
        y="Impact_Num",
        color="Priority",
        text="Number",
        hover_name="Issue",
        color_discrete_map=priority_colors,
        hover_data=["Effort", "Impact", "Confidence"],
        labels={"Effort_Num": "Implementation Effort (Low ➔ High)", "Impact_Num": "Revenue Impact (Low ➔ High)"}
    )
    

    fig.update_traces(
        marker=dict(size=28, line=dict(width=2, color='white')),
        textposition='middle center',
        textfont=dict(color='white', size=11, family="Outfit, sans-serif"),
        hovertemplate='<b>%{hovertext}</b><br><br>Impact: %{customdata[1]}<br>Effort: %{customdata[0]}<br>Confidence: %{customdata[2]}<extra></extra>'
    )
    
    # Draw background quadrant shading or lines
    fig.update_layout(
        xaxis=dict(
            tickmode='array',
            tickvals=[1, 2, 3],
            ticktext=['Low', 'Medium', 'High'],
            range=[0.5, 3.5],
            gridcolor='rgba(0,0,0,0.05)',
            zeroline=False,
            tickfont=dict(color='#64748b')
        ),
        yaxis=dict(
            tickmode='array',
            tickvals=[1, 2, 3],
            ticktext=['Low', 'Medium', 'High'],
            range=[0.5, 3.5],
            gridcolor='rgba(0,0,0,0.05)',
            zeroline=False,
            tickfont=dict(color='#64748b')
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color='#334155')
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=20, r=20, t=10, b=20),
        height=380,
    )
    
    # Add vertical and horizontal dividing lines to mark quadrants
    fig.add_vline(x=2.0, line_width=1, line_dash="dash", line_color="rgba(0, 0, 0, 0.15)")
    fig.add_hline(y=2.0, line_width=1, line_dash="dash", line_color="rgba(0, 0, 0, 0.15)")
    
    # Add quadrant labels
    fig.add_annotation(x=1, y=3, text="🚀 Quick Wins<br>(High Impact / Low Effort)", showarrow=False, font=dict(color="#0284c7", size=10))
    fig.add_annotation(x=3, y=3, text="🛠️ Major Projects<br>(High Impact / High Effort)", showarrow=False, font=dict(color="#d97706", size=10))
    fig.add_annotation(x=1, y=1, text="🪴 Fill-Ins<br>(Low Impact / Low Effort)", showarrow=False, font=dict(color="#64748b", size=10))
    fig.add_annotation(x=3, y=1, text="⏳ Money Pits<br>(Low Impact / High Effort)", showarrow=False, font=dict(color="#dc2626", size=10))

    return fig

def create_pricing_comparison_chart(target_avg, target_min, target_max, comp_avg, comp_min, comp_max, target_domain, comp_domain):
    """Generates a side-by-side bar chart comparing product pricing metrics."""
    fig = go.Figure()
    
    # Target Site bar
    fig.add_trace(go.Bar(
        name=target_domain,
        x=["Min Price", "Avg Price", "Max Price"],
        y=[target_min, target_avg, target_max],
        marker_color='#00b4d8',
        text=[f"${target_min}", f"${target_avg}", f"${target_max}"],
        textposition='auto',
        textfont=dict(color='white')
    ))
    
    # Competitor bar
    fig.add_trace(go.Bar(
        name=comp_domain,
        x=["Min Price", "Avg Price", "Max Price"],
        y=[comp_min, comp_avg, comp_max],
        marker_color='#f77f00',
        text=[f"${comp_min}", f"${comp_avg}", f"${comp_max}"],
        textposition='auto',
        textfont=dict(color='white')
    ))
    
    fig.update_layout(
        barmode='group',
        yaxis=dict(
            title="Price ($ USD)",
            gridcolor='rgba(0,0,0,0.05)',
            tickfont=dict(color='#64748b')
        ),
        xaxis=dict(
            tickfont=dict(color='#334155')
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            font=dict(color='#334155')
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=20, r=20, t=10, b=20),
        height=320
    )
    
    return fig

def random_jitter(min_val, max_val):
    """Helper to get a random float in range for plotting jitter."""
    import random
    return random.uniform(min_val, max_val)
