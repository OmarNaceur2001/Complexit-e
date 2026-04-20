def solve_sjf(tasks):
    # Tri des tâches par durée (D) : O(n log n)
    # n est le nombre de tâches
    tasks.sort(key=lambda x: x['duration']) 
    
    current_time = 0 # Initialisation du temps : O(1)
    schedule = [] # Liste pour stocker l'ordre : O(1)
    
    for task in tasks: # Boucle parcourant n tâches : O(n)
        start_time = current_time # Début de tâche : O(1)
        end_time = current_time + task['duration'] # Fin de tâche : O(1)
        
        # Ajout au planning : O(1)
        schedule.append({
            'id': task['id'],
            'start': start_time,
            'end': end_time
        })
        
        current_time = end_time # Mise à jour du temps : O(1)
        
    return schedule # Retourne le résultat : O(1)

# Complexité Totale : O(n log n)
# Test
data = [{'id': 'T1', 'duration': 5}, {'id': 'T2', 'duration': 2}, {'id': 'T3', 'duration': 8}]
print("SJF Schedule:", solve_sjf(data))