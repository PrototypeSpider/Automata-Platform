try:
    import networkx as nx
    import matplotlib.pyplot as plt
    HAS_NX = True
except ImportError:
    HAS_NX = False

def render_graph_frame(automaton, active_states, pos=None, ax=None):
    if not HAS_NX or not ax: return None
    
    G = nx.MultiDiGraph()
    for (s, sym), dest in automaton["transitions"].items():
        if isinstance(dest, set):
            for d in dest: G.add_edge(s, d, label=sym)
        else:
            G.add_edge(s, dest, label=sym)
            
    if not G.nodes: return None
    
    if pos is None:
        pos = nx.spring_layout(G, k=1.5, iterations=50)
        
    node_colors = ["red" if n in active_states else ("green" if n in automaton.get("final", []) else "lightgray") for n in G.nodes()]
    nx.draw(G, pos, ax=ax, with_labels=True, node_color=node_colors, node_size=1200, font_size=10, font_weight="bold", edge_color="#555")
    
    edge_labels = {(u, v): d["label"] for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, ax=ax, edge_labels=edge_labels)
    
    return pos
