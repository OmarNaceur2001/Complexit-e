import heapq

def solve_lpt(tasks, num_machines):
    # Tri décroissant des tâches : O(n log n)
    tasks.sort(key=lambda x: x['duration'], reverse=True)
    
    # Création d'un tas (heap) pour gérer les machines : O(m)
    # m est le nombre de machines
    machines = [0] * num_machines 
    heapq.heapify(machines) 
    
    assignments = [] # O(1)

    for task in tasks: # Parcourt n tâches : O(n)
        # On récupère la machine qui finit le plus tôt : O(log m)
        earliest_finish = heapq.heappop(machines)
        
        start_time = earliest_finish # O(1)
        end_time = start_time + task['duration'] # O(1)
        
        assignments.append((task['id'], start_time, end_time)) # O(1)
        
        # On remet la machine dans le tas avec sa nouvelle heure de fin : O(log m)
        heapq.heappush(machines, end_time)

    return assignments # O(1)

# Complexité Totale : O(n log n + n log m)
data = [{'id': 'T1', 'duration': 10}, {'id': 'T2', 'duration': 4}, {'id': 'T3', 'duration': 7}]
print("LPT Multi-Machine:", solve_lpt(data, 2))