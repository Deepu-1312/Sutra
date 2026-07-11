import json
import networkx as nx
import community as community_louvain
from app.core.database import get_db

def build_network_graph(entity_query: str = None):
    """
    Queries DuckDB to build the criminal network graph.
    Optimized to fetch only relevant threat actors (rowdy sheeters, ring members)
    and their 2-hop egocentric neighbors, preventing giant-component hangs.
    """
    db = get_db()
    
    if entity_query:
        eq = f"%{entity_query}%"
        
        # 1. Match accused
        acc_rows = db.execute("SELECT accused_id FROM accused WHERE accused_id LIKE ? OR name LIKE ?", [eq, eq]).fetchall()
        acc_ids = [r[0] for r in acc_rows]
        
        # 2. Match incidents
        fir_rows = db.execute("SELECT fir_no FROM incidents WHERE fir_no LIKE ?", [eq]).fetchall()
        fir_nos = [r[0] for r in fir_rows]
        
        # 3. Match accounts
        acct_rows = db.execute("SELECT account_id FROM financial_accounts WHERE account_id LIKE ?", [eq]).fetchall()
        acct_ids = [r[0] for r in acct_rows]
        
        target_accused = set(acc_ids)
        target_firs = set(fir_nos)
        target_accounts = set(acct_ids)
        
        # Hop 1 expansion
        if target_accused:
            for a_id in target_accused:
                f_rows = db.execute("SELECT fir_no FROM incidents WHERE accused_ids LIKE ?", [f"%{a_id}%"]).fetchall()
                target_firs.update([r[0] for r in f_rows])
                acc_rows = db.execute("SELECT account_id FROM financial_accounts WHERE owner_id = ?", [a_id]).fetchall()
                target_accounts.update([r[0] for r in acc_rows])
                
        if target_firs:
            for fir in list(target_firs):
                acc_ids_str = db.execute("SELECT accused_ids FROM incidents WHERE fir_no = ?", [fir]).fetchone()
                if acc_ids_str and acc_ids_str[0]:
                    try:
                        ids = json.loads(acc_ids_str[0])
                        target_accused.update(ids)
                    except Exception:
                        pass
                        
        if target_accounts:
            for acct in list(target_accounts):
                owner = db.execute("SELECT owner_id FROM financial_accounts WHERE account_id = ?", [acct]).fetchone()
                if owner and owner[0]:
                    target_accused.add(owner[0])
                txn_rows = db.execute("SELECT src_account, dst_account FROM transactions WHERE src_account = ? OR dst_account = ?", [acct, acct]).fetchall()
                for src, dst in txn_rows:
                    target_accounts.add(src)
                    target_accounts.add(dst)
                    
        # Hop 2 expansion
        for a_id in list(target_accused):
            f_rows = db.execute("SELECT fir_no FROM incidents WHERE accused_ids LIKE ?", [f"%{a_id}%"]).fetchall()
            target_firs.update([r[0] for r in f_rows])
            acc_rows = db.execute("SELECT account_id FROM financial_accounts WHERE owner_id = ?", [a_id]).fetchall()
            target_accounts.update([r[0] for r in acc_rows])
            
        for acct in list(target_accounts):
            txn_rows = db.execute("SELECT src_account, dst_account FROM transactions WHERE src_account = ? OR dst_account = ?", [acct, acct]).fetchall()
            for src, dst in txn_rows:
                target_accounts.add(src)
                target_accounts.add(dst)
                
        if not target_accused and not target_firs and not target_accounts:
            return {"elements": []}
            
        acc_list = list(target_accused)
        fir_list = list(target_firs)
        acct_list = list(target_accounts)
        
        acc_placeholders = ",".join(["?"] * len(acc_list)) if acc_list else "NULL"
        fir_placeholders = ",".join(["?"] * len(fir_list)) if fir_list else "NULL"
        acct_placeholders = ",".join(["?"] * len(acct_list)) if acct_list else "NULL"
        
        accused_df = db.execute(f"SELECT accused_id, name, age, gender, rowdy_sheeter, linked_accounts FROM accused WHERE accused_id IN ({acc_placeholders})", acc_list).fetchdf() if acc_list else db.execute("SELECT accused_id, name, age, gender, rowdy_sheeter, linked_accounts FROM accused WHERE FALSE").fetchdf()
        incidents_df = db.execute(f"SELECT fir_no, crime_head, ps_jurisdiction, property_value, datetime_occurrence, accused_ids FROM incidents WHERE fir_no IN ({fir_placeholders})", fir_list).fetchdf() if fir_list else db.execute("SELECT fir_no, crime_head, ps_jurisdiction, property_value, datetime_occurrence, accused_ids FROM incidents WHERE FALSE").fetchdf()
        accounts_df = db.execute(f"SELECT account_id, owner_id, bank_name FROM financial_accounts WHERE account_id IN ({acct_placeholders})", acct_list).fetchdf() if acct_list else db.execute("SELECT account_id, owner_id, bank_name FROM financial_accounts WHERE FALSE").fetchdf()
        txns_df = db.execute(f"SELECT txn_id, src_account, dst_account, amount, ts FROM transactions WHERE src_account IN ({acct_placeholders}) OR dst_account IN ({acct_placeholders})", acct_list + acct_list).fetchdf() if acct_list else db.execute("SELECT txn_id, src_account, dst_account, amount, ts FROM transactions WHERE FALSE").fetchdf()
        
    else:
        # Default: rowdy sheeters and ring members
        ring_accused = db.execute("SELECT DISTINCT unnest(str_split(replace(replace(accused_ids, '[', ''), ']', ''), ', ')) FROM incidents WHERE fir_no LIKE 'RING-%'").fetchall()
        ring_acc_ids = [r[0].strip().replace('"', '') for r in ring_accused if r[0]]
        
        rowdy_accused = db.execute("SELECT accused_id FROM accused WHERE rowdy_sheeter = TRUE").fetchall()
        rowdy_acc_ids = [r[0] for r in rowdy_accused]
        
        active_acc_ids = list(set(ring_acc_ids + rowdy_acc_ids))
        
        if not active_acc_ids:
            return {"elements": []}
            
        acc_placeholders = ",".join(["?"] * len(active_acc_ids))
        
        accused_df = db.execute(f"SELECT accused_id, name, age, gender, rowdy_sheeter, linked_accounts FROM accused WHERE accused_id IN ({acc_placeholders})", active_acc_ids).fetchdf()
        
        fir_nos = set()
        for a_id in active_acc_ids:
            f_rows = db.execute("SELECT fir_no FROM incidents WHERE accused_ids LIKE ?", [f"%{a_id}%"]).fetchall()
            fir_nos.update([r[0] for r in f_rows])
            
        wave_firs = db.execute("SELECT fir_no FROM incidents WHERE fir_no LIKE 'WAVE-%' OR fir_no LIKE 'RING-%'").fetchall()
        fir_nos.update([r[0] for r in wave_firs])
        
        fir_list = list(fir_nos)
        fir_placeholders = ",".join(["?"] * len(fir_list)) if fir_list else "NULL"
        
        incidents_df = db.execute(f"SELECT fir_no, crime_head, ps_jurisdiction, property_value, datetime_occurrence, accused_ids FROM incidents WHERE fir_no IN ({fir_placeholders})", fir_list).fetchdf() if fir_list else db.execute("SELECT fir_no, crime_head, ps_jurisdiction, property_value, datetime_occurrence, accused_ids FROM incidents WHERE FALSE").fetchdf()
        
        accounts_df = db.execute(f"SELECT account_id, owner_id, bank_name FROM financial_accounts WHERE owner_id IN ({acc_placeholders})", active_acc_ids).fetchdf()
        active_acct_ids = accounts_df['account_id'].tolist()
        
        acct_placeholders = ",".join(["?"] * len(active_acct_ids)) if active_acct_ids else "NULL"
        txns_df = db.execute(f"SELECT txn_id, src_account, dst_account, amount, ts FROM transactions WHERE src_account IN ({acct_placeholders}) OR dst_account IN ({acct_placeholders})", active_acct_ids + active_acct_ids).fetchdf() if active_acct_ids else db.execute("SELECT txn_id, src_account, dst_account, amount, ts FROM transactions WHERE FALSE").fetchdf()
        
        txn_acct_ids = set()
        if not txns_df.empty:
            txn_acct_ids.update(txns_df['src_account'].tolist())
            txn_acct_ids.update(txns_df['dst_account'].tolist())
            
        all_acct_ids = list(set(active_acct_ids + list(txn_acct_ids)))
        all_acct_placeholders = ",".join(["?"] * len(all_acct_ids)) if all_acct_ids else "NULL"
        
        accounts_df = db.execute(f"SELECT account_id, owner_id, bank_name FROM financial_accounts WHERE account_id IN ({all_acct_placeholders})", all_acct_ids).fetchdf() if all_acct_ids else db.execute("SELECT account_id, owner_id, bank_name FROM financial_accounts WHERE FALSE").fetchdf()

    # Reconstruct network graph
    G = nx.Graph()
    node_attributes = {}
    
    for _, row in accused_df.iterrows():
        a_id = row['accused_id']
        name = row['name'] or f"Accused {a_id[-6:]}"
        node_attributes[a_id] = {
            "id": a_id,
            "label": name,
            "type": "accused",
            "age": int(row['age']) if row['age'] else None,
            "gender": row['gender'],
            "rowdy_sheeter": bool(row['rowdy_sheeter'])
        }
        G.add_node(a_id)
        
        try:
            accounts = json.loads(row['linked_accounts']) if row['linked_accounts'] else []
            for acc in accounts:
                if acc:
                    G.add_node(acc)
                    G.add_edge(a_id, acc, type="link", label="owns account")
                    if acc not in node_attributes:
                        node_attributes[acc] = {
                            "id": acc,
                            "label": f"Account {acc[-6:]}",
                            "type": "account",
                            "bank_name": "Unknown"
                        }
        except Exception:
            pass

    for _, row in accounts_df.iterrows():
        acc_id = row['account_id']
        owner = row['owner_id']
        bank = row['bank_name']
        
        if acc_id not in node_attributes:
            node_attributes[acc_id] = {
                "id": acc_id,
                "label": f"{bank} ({acc_id[-6:]})",
                "type": "account",
                "bank_name": bank
            }
        else:
            node_attributes[acc_id]["label"] = f"{bank} ({acc_id[-6:]})"
            node_attributes[acc_id]["bank_name"] = bank
            
        G.add_node(acc_id)
        if owner and owner in G:
            G.add_edge(owner, acc_id, type="link", label="owns account")

    for _, row in incidents_df.iterrows():
        fir = row['fir_no']
        crime = row['crime_head']
        ps = row['ps_jurisdiction']
        val = float(row['property_value']) if row['property_value'] else 0.0
        dt = str(row['datetime_occurrence'])
        
        node_attributes[fir] = {
            "id": fir,
            "label": fir,
            "type": "incident",
            "crime_head": crime,
            "ps": ps,
            "property_value": val,
            "date": dt
        }
        G.add_node(fir)
        
        try:
            acc_ids = json.loads(row['accused_ids']) if row['accused_ids'] else []
            for a_id in acc_ids:
                if a_id:
                    if a_id not in G:
                        G.add_node(a_id)
                        node_attributes[a_id] = {
                            "id": a_id,
                            "label": f"Accused {a_id[-6:]}",
                            "type": "accused",
                            "age": None,
                            "gender": "Unknown",
                            "rowdy_sheeter": False
                        }
                    G.add_edge(a_id, fir, type="co_offending", label="accused in")
        except Exception:
            pass

    for _, row in txns_df.iterrows():
        src = row['src_account']
        dst = row['dst_account']
        amount = float(row['amount'])
        txn_id = row['txn_id']
        ts = str(row['ts'])
        
        for acc in [src, dst]:
            if acc not in G:
                G.add_node(acc)
                node_attributes[acc] = {
                    "id": acc,
                    "label": f"Account {acc[-6:]}",
                    "type": "account",
                    "bank_name": "Unknown"
                }
        
        G.add_edge(src, dst, type="transaction", label=f"TXN: Rs {amount:,.0f}", amount=amount, txn_id=txn_id, date=ts)

    if len(G) == 0:
        return {"elements": []}

    # Compute Centrality Metrics
    try:
        deg_centrality = nx.degree_centrality(G)
    except Exception:
        deg_centrality = {n: 0.0 for n in G.nodes()}
        
    try:
        bet_centrality = nx.betweenness_centrality(G)
    except Exception:
        bet_centrality = {n: 0.0 for n in G.nodes()}
        
    try:
        eig_centrality = nx.eigenvector_centrality(G, max_iter=1000)
    except Exception:
        eig_centrality = nx.degree_centrality(G)

    # Compute Louvain Communities
    try:
        communities = community_louvain.best_partition(G)
    except Exception:
        communities = {n: 0 for n in G.nodes()}

    # Format Elements
    elements = []
    for node in G.nodes():
        attr = node_attributes.get(node, {"id": node, "label": node, "type": "unknown"})
        attr["degree_centrality"] = round(deg_centrality.get(node, 0.0), 4)
        attr["betweenness_centrality"] = round(bet_centrality.get(node, 0.0), 4)
        attr["eigenvector_centrality"] = round(eig_centrality.get(node, 0.0), 4)
        attr["community"] = communities.get(node, 0)
        attr["size"] = 30 + (bet_centrality.get(node, 0.0) * 80)
        elements.append({"data": attr})
        
    for u, v, data in G.edges(data=True):
        elements.append({
            "data": {
                "id": f"edge-{u}-{v}",
                "source": u,
                "target": v,
                "type": data.get("type", "link"),
                "label": data.get("label", ""),
                "amount": data.get("amount", 0.0),
                "txn_id": data.get("txn_id", ""),
                "date": data.get("date", "")
            }
        })

    return {"elements": elements}
