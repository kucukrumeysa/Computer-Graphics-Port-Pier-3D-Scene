import sys

def get_bbox(filename):
    min_v = [float('inf'), float('inf'), float('inf')]
    max_v = [float('-inf'), float('-inf'), float('-inf')]
    with open(filename, 'r') as f:
        for line in f:
            if line.startswith('v '):
                parts = line.split()
                if len(parts) >= 4:
                    x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                    min_v[0] = min(min_v[0], x)
                    min_v[1] = min(min_v[1], y)
                    min_v[2] = min(min_v[2], z)
                    
                    max_v[0] = max(max_v[0], x)
                    max_v[1] = max(max_v[1], y)
                    max_v[2] = max(max_v[2], z)
    return min_v, max_v

for model in ['models/uploads_files_3008577_port+obj.obj']:
    try:
        min_v, max_v = get_bbox(model)
        print(f"{model}:")
        print(f"  Min: {min_v}")
        print(f"  Max: {max_v}")
        print(f"  Center: {[(min_v[i]+max_v[i])/2 for i in range(3)]}")
        print(f"  Size: {[max_v[i]-min_v[i] for i in range(3)]}")
    except Exception as e:
        print(f"Error reading {model}: {e}")
