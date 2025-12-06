import tkinter as tk
import math
import time

IMAGE_FILE = "chimapfinale.png"
TARGET_W = 968
TARGET_H = 638
VISUALIZATION_DELAY = 0.5

nodes = {
    "A": (245.4, 37.2), "B": (136.5, 159.1), "C": (180.3, 197), "D": (75.7, 222.8),
    "E": (230.1, 246.4), "F": (312.4, 324.8), "G": (341.6, 298), "H": (424.3, 201.8),
    "I": (482.5, 138.1), "J": (550.6, 201.8), "K": (600.3, 0), "L": (767.3, 148.6),
    "M": (853, 50.7), "N": (906.7, 82.1), "O": (815.5, 188.7), "P": (681.6, 248.7),
    "Q": (960.9, 324.8), "R": (877.5, 423.6), "S": (790.9, 530), "T": (867, 597.3),
    "U": (698.6, 618.3), "V": (589.8, 348.5), "W": (503.5, 447.9), "X": (418, 545),
    "Y": (498.5, 617), "Z": (355.6, 617), "Z1": (251.1, 396.6), "Z2": (297.5, 617),
    "Z3": (166.2, 497.8), "Z4": (78.7, 591), "Z5": (0, 513.6), "Z6": (89.2, 402.6)
}

edges = {
    "A": ["B", "H"],
    "B": ["A", "C", "D"],
    "C": ["B"],
    "D": ["B", "Z1"],
    "E": ["F"],
    "F": ["E", "G", "Z1"],
    "G": ["F", "H", "W"],
    "H": ["A","G","V","I"],
    "I": ["H", "K", "J"],
    "J": ["I"],
    "K": ["I","L"],
    "L": ["K", "M", "O","P"],
    "M": ["L"],
    "N": ["O"],
    "O": ["L", "N", "Q"],
    "P": ["L", "R", "V"],
    "Q": ["O", "R"],
    "R": ["Q","P", "S"],
    "S": ["R", "T", "U","V"],
    "T": ["S"],
    "U": ["S", "W"],
    "V": ["H", "P", "W","S"],
    "W": ["G", "X", "V","U"],
    "X": ["Z1", "Z","W", "Y"],
    "Y": ["X"],
    "Z": ["X"],
    "Z1": ["D", "F","Z3", "X"],
    "Z2": ["Z3"],
    "Z3": ["Z1", "Z2","Z4"],
    "Z4": ["Z3", "Z5"],
    "Z5": ["Z4", "Z6"],
    "Z6": ["Z5"]
}

def euclid(a, b):
    xa, ya = nodes[a]
    xb, yb = nodes[b]
    return math.hypot(xa - xb, ya - yb)

def a_star(start, goal):
    open_set = {start}
    came_from = {}
    g = {n: float('inf') for n in nodes}
    g[start] = 0.0
    f = {n: float('inf') for n in nodes}
    f[start] = euclid(start, goal)

    visited_order = []
    explored_edges = []

    while open_set:
        current = min(open_set, key=lambda n: f[n])
        open_set.remove(current)
        visited_order.append(current)

        if current == goal:
            path = []
            cur = current
            while cur in came_from:
                path.append(cur)
                cur = came_from[cur]
            path.append(start)
            path.reverse()
            return path, visited_order, g, f, explored_edges

        for neigh in edges.get(current, []):
            explored_edges.append((current, neigh))

            tentative = g[current] + euclid(current, neigh)
            if tentative < g[neigh]:
                came_from[neigh] = current
                g[neigh] = tentative
                f[neigh] = tentative + euclid(neigh, goal)
                if neigh not in open_set:
                    open_set.add(neigh)

    return None, visited_order, g, f, explored_edges

root = tk.Tk()
root.title("A* Pathfinding — Map View (Explored blue, Path red)")

main_frame = tk.Frame(root)
main_frame.pack(padx=12, pady=12)

left_frame = tk.Frame(main_frame)
left_frame.grid(row=0, column=0, sticky="n")

tk.Label(left_frame, text="Start Node:").grid(row=0, column=0, sticky="w")
start_entry = tk.Entry(left_frame, width=8)
start_entry.grid(row=0, column=1, sticky="w")
start_entry.insert(0, "A")

tk.Label(left_frame, text="Goal Node:").grid(row=1, column=0, sticky="w")
goal_entry = tk.Entry(left_frame, width=8)
goal_entry.grid(row=1, column=1, sticky="w")
goal_entry.insert(0, "Z1")

find_btn = tk.Button(left_frame, text="Find Path")
find_btn.grid(row=2, column=0, columnspan=2, pady=6)

try:
    original = tk.PhotoImage(file=IMAGE_FILE)
except Exception as e:
    tk.messagebox = tk.messagebox if hasattr(tk, 'messagebox') else None
    print("Error loading image:", e)
    raise SystemExit("Cannot load image.")

scale_w = TARGET_W / original.width()
scale_h = TARGET_H / original.height()
zoom_factor = max(1, int(min(scale_w, scale_h)))
resized = original.zoom(zoom_factor, zoom_factor)

if resized.width() > TARGET_W or resized.height() > TARGET_H:
    sub_x = max(1, int(round(resized.width() / TARGET_W)))
    sub_y = max(1, int(round(resized.height() / TARGET_H)))
    resized = resized.subsample(sub_x, sub_y)

IMG_W = resized.width()
IMG_H = resized.height()

canvas = tk.Canvas(left_frame, width=IMG_W, height=IMG_H, bg="white")
canvas.grid(row=3, column=0, columnspan=2, pady=6)
canvas_image = canvas.create_image(0, 0, anchor="nw", image=resized)

scale_x = IMG_W / TARGET_W
scale_y = IMG_H / TARGET_H

def node_to_canvas_xy(node_name):
    x, y = nodes[node_name]
    return x * scale_x, y * scale_y

NODE_MARK_R = 5
node_item_ids = {}

def draw_nodes():
    canvas.delete("node_marker", "node_label")
    for n, (x, y) in nodes.items():
        cx, cy = node_to_canvas_xy(n)
        item = canvas.create_oval(cx - NODE_MARK_R, cy - NODE_MARK_R,
                                  cx + NODE_MARK_R, cy + NODE_MARK_R,
                                  fill="black", outline="", tags=("node_marker",))
        node_item_ids[n] = item
        canvas.create_text(cx + NODE_MARK_R + 2, cy - NODE_MARK_R, text=n,
                           anchor="w", font=("Arial", 9), tags=("node_label",))

draw_nodes()

right_frame = tk.Frame(main_frame)
right_frame.grid(row=0, column=1, padx=(12,0), sticky="n")

tk.Label(right_frame, text="Computation & Traversal Log:").pack(anchor="w")
result_box = tk.Text(right_frame, width=46, height=28)
result_box.pack()

def clear_drawings():
    canvas.delete("explored_edge")
    canvas.delete("path_edge")
    canvas.tag_raise("node_marker")
    canvas.tag_raise("node_label")

def draw_explored_edges(edges_list):
    drawn = set()
    for a, b in edges_list:
        und = tuple(sorted((a,b)))
        if und in drawn:
            continue
        drawn.add(und)
        x1, y1 = node_to_canvas_xy(a)
        x2, y2 = node_to_canvas_xy(b)
        canvas.create_line(x1, y1, x2, y2, fill="#3b82f6", width=3, dash=(6,4),
                           tags=("explored_edge",))
        root.update()
        time.sleep(VISUALIZATION_DELAY)

def draw_path(path_nodes):
    if not path_nodes or len(path_nodes) < 2:
        return
    for i in range(len(path_nodes)-1):
        a = path_nodes[i]
        b = path_nodes[i+1]
        x1, y1 = node_to_canvas_xy(a)
        x2, y2 = node_to_canvas_xy(b)
        canvas.create_line(x1, y1, x2, y2, fill="#e11d48", width=6, tags=("path_edge",))
    for n in path_nodes:
        cx, cy = node_to_canvas_xy(n)
        canvas.create_oval(cx-6, cy-6, cx+6, cy+6, fill="#e11d48", outline="", tags=("path_edge",))

def on_find():
    result_box.delete("1.0", "end")
    clear_drawings()
    draw_nodes()

    start = start_entry.get().strip()
    goal = goal_entry.get().strip()
    if start not in nodes or goal not in nodes:
        result_box.insert("end", "Invalid start or goal node name.\n")
        return

    result_box.insert("end", f"Running A* from {start} to {goal}...\n\n")
    root.update()

    path, visited_order, g, f, explored = a_star(start, goal)

    draw_explored_edges(explored)

    if path:
        draw_path(path)
        total_cost = g[path[-1]]
        result_box.insert("end", f"Shortest path: {' -> '.join(path)}\n")
        result_box.insert("end", f"Total cost (px): {total_cost:.2f}\n\n")
    else:
        result_box.insert("end", "No path found.\n\n")

    result_box.insert("end", "Visited order:\n")
    result_box.insert("end", ", ".join(visited_order) + "\n\n")

    result_box.insert("end", "Node costs (g, f):\n")
    for n in visited_order:
        gv = g.get(n, float('inf'))
        fv = f.get(n, float('inf'))
        gv_s = "inf" if gv == float('inf') else f"{gv:.2f}"
        fv_s = "inf" if fv == float('inf') else f"{fv:.2f}"
        result_box.insert("end", f"{n}: g={gv_s}  f={fv_s}\n")

    canvas.tag_raise("node_marker")
    canvas.tag_raise("node_label")

find_btn.configure(command=on_find)

root.update()
root.mainloop()
