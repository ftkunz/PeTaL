from flask import Flask, jsonify, request
from flask_cors import CORS
from neo4j import GraphDatabase

app = Flask(__name__)
CORS(app) # Crucial: Allows the React app (port 3000) to talk to Python (port 5000)

# --- Configuration ---
URI = "neo4j://127.0.0.1:7687"
USER = "neo4j"
PASSWORD = "YOUR_PASSWORD_HERE" # <--- Change this to your password

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

# --- Route 1: Get all labels for the "How does nature..." dropdown ---
@app.route('/getalllabels', methods=['GET'])
def get_all_labels():
    with driver.session() as session:
        # Matches the 'Label' nodes you created with csv-to-db.py
        result = session.run("MATCH (l:Label) RETURN l.name as id, l.level2 as l2, l.level3 as l3")
        
        items = []
        for record in result:
            items.append({
                "level3": {"S": record["l3"]},
                "level2": {"S": record["l2"]},
                "SortKey": {"S": record["id"]}
            })
        return jsonify({"Items": items})

# --- Route 2: Get articles for a specific selected label ---
@app.route('/getarticles')
def get_articles():
    selected_label = request.args.get('level3', '')
    
    # We'll search for the label name case-insensitively 
    # and check if it contains the string sent by React
    with driver.session() as session:
        query = """
        MATCH (a:Article)-[r:MATCHES]->(l:Label)
        WHERE l.name =~ ('(?i).*' + $name + '.*')
        RETURN a.title as title, a.url as url, a.abstract as abs, 
               r.score as score, a.id as id
        """
        result = session.run(query, name=selected_label)
        
        items = []
        for record in result:
            items.append({
                "title": {"S": str(record["title"] or "Untitled")},
                "url": {"S": str(record["url"] or "#")},
                "abstract": {"S": str(record["abs"] or "No abstract available")},
                "score": {"S": str(record["score"] or "1.0")},
                "SortKey": {"S": str(record["id"] or "N/A")},
                "venue": {"S": "NASA PeTaL"}
            })
        
        # THIS PRINT IS CRUCIAL - check your terminal!
        print(f"DEBUG: React asked for '{selected_label}'. Database found {len(items)} matches.")
        
        return jsonify({"Items": items})

if __name__ == '__main__':
    app.run(port=5000, debug=True)