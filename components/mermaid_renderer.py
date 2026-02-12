"""
VisuLearn AI - Mermaid Diagram Renderer
Renders Mermaid.js diagrams inside Streamlit using an HTML component.
"""

import streamlit as st
import streamlit.components.v1 as components


def render_mermaid(mermaid_code: str, height: int = 500):
    """
    Render a Mermaid.js diagram inside a Streamlit app.

    Uses the official Mermaid CDN for client-side rendering.
    """
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
        <style>
            body {{
                background: transparent;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100%;
                margin: 0;
                padding: 1rem;
                overflow: auto;
            }}
            .mermaid {{
                font-family: 'Inter', sans-serif;
            }}
            .mermaid .node rect,
            .mermaid .node polygon {{
                fill: #1A1F2E !important;
                stroke: #4CAF50 !important;
                stroke-width: 2px !important;
                rx: 10px !important;
            }}
            .mermaid .nodeLabel {{
                color: #FAFAFA !important;
                font-size: 14px !important;
            }}
            .mermaid .edgePath .path {{
                stroke: #81C784 !important;
                stroke-width: 2px !important;
            }}
            .mermaid .edgeLabel {{
                color: #9CA3AF !important;
                background: #0E1117 !important;
                font-size: 12px !important;
            }}
            .mermaid marker {{
                fill: #81C784 !important;
            }}
        </style>
    </head>
    <body>
        <div class="mermaid">
{mermaid_code}
        </div>
        <script>
            mermaid.initialize({{
                startOnLoad: true,
                theme: 'dark',
                themeVariables: {{
                    primaryColor: '#1A1F2E',
                    primaryTextColor: '#FAFAFA',
                    primaryBorderColor: '#4CAF50',
                    lineColor: '#81C784',
                    secondaryColor: '#222840',
                    tertiaryColor: '#0E1117',
                    fontSize: '15px'
                }},
                flowchart: {{
                    htmlLabels: true,
                    curve: 'basis'
                }}
            }});
        </script>
    </body>
    </html>
    """
    components.html(html, height=height, scrolling=True)
