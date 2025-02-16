from lang import parse_project
from stats import create_recap
from graph import create_network_graph
import json

GRAPH_PDF_PATH = "dependencyGraph.pdf"
# PATH = "/Users/olivierbazin/repos-external/chess/apis/berserk/berserk"
PATH = "/Users/olivierbazin/Documents/nova-atp-server"

dependencies = parse_project(PATH)
recap = create_recap(dependencies)
print(json.dumps(recap, indent=4))
create_network_graph(dependencies, PATH, GRAPH_PDF_PATH)
