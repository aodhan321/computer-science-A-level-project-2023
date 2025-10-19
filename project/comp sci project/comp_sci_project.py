# Definition of the Graph class to represent a graph and calculate the shortest path
from collections import deque
import urllib.parse
import math
import requests
from requests.structures import CaseInsensitiveDict
import plotly.graph_objs as go


INFINITY = float("inf")

class Graph:
    def __init__(self, filename):
      # Initialize the graph with the data from the specified file

      graph_edges = []
      with open("project test data.txt") as fhandle:
          # Read the file to extract the edges and their costs
        for line in fhandle:
          edge_from, edge_to, cost, *_ = line.strip().split(",")
          graph_edges.append((edge_from, edge_to, float(cost)))

      self.nodes = set()
      for edge in graph_edges:
        self.nodes.update([edge[0], edge[1]])
        
      self.adjacency_list = {node: set() for node in self.nodes}
      for edge in graph_edges:
        self.adjacency_list[edge[0]].add((edge[1], edge[2]))
          
    def search(self,search_node):
      with open("nodes.txt", "r") as fhandle:
        for line in fhandle:
          nodeid, lat,long = line.strip().split(",")
          if nodeid == search_node:
            return True
    
          
          
    def shortest_path(self, start_node, end_node):
        # Calculate the shortest path from start_node to end_node using Dijkstra's algorithm

      unvisited_nodes = self.nodes.copy() 
      distance_from_start = {node: (0 if node == start_node else INFINITY) for node in self.nodes}

      previous_node = {node: None for node in self.nodes}
      while unvisited_nodes:
        # Iterate through the unvisited nodes to find the shortest path

        current_node = min(unvisited_nodes, key=lambda node: distance_from_start[node])
        unvisited_nodes.remove(current_node)
        if distance_from_start[current_node] == INFINITY:
          break
          
        for neighbor, distance in self.adjacency_list[current_node]:
          # Iterate through the neighbors of the current node to update the distances
          new_path = distance_from_start[current_node] + distance
          if new_path < distance_from_start[neighbor]:
            distance_from_start[neighbor] = new_path
            previous_node[neighbor] = current_node

        if current_node == end_node:
                break 
      path = deque()
      current_node = end_node
      while previous_node[current_node] is not None:
        path.appendleft(current_node)
        current_node = previous_node[current_node]
      path.appendleft(start_node)
      
      for item in range (0,len(path)):
        
        path[item] = reduce_address(get_address(path[item]))
        
      
      path = list(set(path))
      

      
      return path, distance_from_start[end_node]
      
def get_lat_long(nodeID):
  # Find the latitude and longitude of a node from its ID
  with open("nodes.txt") as fhandle:
    for line in fhandle:
      nodeid,long,lat = line.strip().split(",")
      if nodeid == nodeID:
        return lat,long
  
def main():
  filename = "project test data.txt"
  graph = Graph(filename)
  globe()
  print(get_lat_long("4727573000"))
  print(get_lat_long("482218264"))
  start =get_nodeid(input("what is your location "))
  while graph.search(start) == False:
    start = get_nodeid(input("what is your location "))
  end = get_nodeid(input("where would you like to go "))
  while graph.search(end) == False:
    end = get_nodeid(input("where would you like to go "))
      
    
  returned_path, returned_distance = graph.shortest_path(start, end)
  lat,long = get_lat_long(start)
  start = get_address(lat,long)
  lat, long = get_lat_long(end)
  end = get_address(lat,long)
  
  print('\n      start/end nodes: {0} -> {1}'.format(get_address(get_lat_long(start)), get_address(get_lat_long(end))))
  print('      shortest path: {0}'.format(returned_path))
  print('      total distance: {0}'.format(returned_distance/1000),"km")

def get_address(lat, long):
  # Get the address of a node from its ID      
  lat = str(lat)
  long = str(long)
  api_key = "15d36eed8c3c4b2983a38c4dcc5c8686"
  url = "https://api.geoapify.com/v1/geocode/reverse?lat="+lat+"&lon="+long+"&format=json&apiKey="+api_key
  response = requests.get(url)
  address = response.json()['results'][0]['formatted']
  return address

def haversine(lon1, lat1, lon2, lat2):
  # Mathematical formula to calculate the distance between two points on a sphere
  lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
  
  dlat = lat2 - lat1
  dlon = lon2 - lon1
  
  a = math.sin(dlat/2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2) ** 2
  c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

  distance = 6371 * c
  
  return distance

def reduce_address(address):
  # Reduce the address to a smaller format
  if address.count(",") == 5:
    name, name2, street, city , zipcode, country = address.split(",") 
  elif address.count(",") == 4:
    name, street, city, zipcode, country = address.split(",") 
    address = name + " " + street 
  elif address.count(",") == 3:
    name, street, zipcode, country = address.split(",")
  else:
    print(address)
    name, street, country = address.split(",")
  address = name + " " + street
  return address

def get_nodeid(address):
  # Find the nodeid from an address
  address = str(address)
  encoded_address = urllib.parse.quote(address, safe='')
  url = "https://api.geoapify.com/v1/geocode/search?text="+encoded_address+"&apiKey=15d36eed8c3c4b2983a38c4dcc5c8686"

  headers = CaseInsensitiveDict()
  headers["Accept"] = "application/json"

  resp = requests.get(url, headers=headers)
  nodelong = float(resp.json()["features"][0]["properties"]["lon"])
  nodelat = float((resp.json()['features'][0]['properties']['lat']))

  closestnode = None
  distance = float("inf")
  
  with open("nodes.txt", "r") as fhandle:
    for line in fhandle:
      # Itereate through the nodes and find the closest node to the address
      nodeid,lat,long = line.strip().split(",")
      haversineDistance = haversine(nodelong,nodelat,float(lat),float(long))
      
      if haversineDistance < distance:
        closestnode = nodeid
        distance = haversineDistance
        
        
  return closestnode


      
def globe():
  # Create a globe plot
  fig = go.Figure()

  with open("nodes.txt", "r") as fhandle:
    for line in fhandle:
      nodeid,lat,long = line.strip().split(",")
      latArray = []
      latArray.append(lat)
      longArray = []
      longArray.append(long)
  fig.add_trace(go.Scattergeo(
            lon=longArray,
            lat=latArray,
            mode='markers',
            marker=dict(
                size=10,
                color='red',
                opacity=0.8,
                line=dict(width=1, color='white')
            ),
            name='City Nodes'
        ))

  fig.update_geos(projection_type="orthographic", showland=True, landcolor="rgb(243, 243, 243)", 
                  oceancolor="rgb(166, 200, 255)", showocean=True, showcountries=True)

  fig.update_layout(title='City Nodes on Globe')

  # Show the plot
  fig.show()


  
if __name__ == "__main__":
    main()


