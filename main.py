import pygame
import heapq
import os
import math
import random

pygame.init()

WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tráfico Inteligente FINAL SIN ATASCOS")

font = pygame.font.SysFont("arial", 16)
clock = pygame.time.Clock()

current_path = os.path.dirname(__file__)
image_path = os.path.join(current_path, "ciudad.png")

map_img = pygame.image.load(image_path)
map_img = pygame.transform.scale(map_img, (WIDTH, HEIGHT))


nodes = {
    "A": {"pos": (210, 20)},
    "B": {"pos": (560, 20)},
    "C": {"pos": (910, 20)},
    "D": {"pos": (20, 230)},
    "E": {"pos": (210, 230)},
    "F": {"pos": (560, 230)},
    "G": {"pos": (910, 230)},
    "H": {"pos": (980, 230)},
    "I": {"pos": (20, 560)},
    "J": {"pos": (210, 560)},
    "K": {"pos": (560, 560)},
    "L": {"pos": (910, 560)},
    "M": {"pos": (980, 560)},
    "N": {"pos": (210, 650)},
    "O": {"pos": (560, 650)}
}


def nearest_node(x, y):
    closest = None
    min_dist = float("inf")
    for n in nodes:
        nx, ny = nodes[n]["pos"]
        d = math.dist((x, y), (nx, ny))
        if d < min_dist:
            min_dist = d
            closest = n
    return closest


class TrafficLight:
    def __init__(self, node):
        self.node = node
        self.timer = 0
        self.state = "green"

    def update(self):
        self.timer += 1
        if self.timer > 120:
            self.state = "red" if self.state == "green" else "green"
            self.timer = 0

    def draw(self):
        x, y = nodes[self.node]["pos"]
        color = (0,255,0) if self.state == "green" else (255,0,0)
        pygame.draw.circle(screen, color, (x+12, y-12), 6)

traffic_lights = [
    TrafficLight("E"),
    TrafficLight("F"),
    TrafficLight("J"),
    TrafficLight("K"),
]



def manhattan(n1, n2):
    x1, y1 = nodes[n1]["pos"]
    x2, y2 = nodes[n2]["pos"]
    return abs(x1 - x2) + abs(y1 - y2)

graph = {node: {} for node in nodes}

connections = [
    ("A","E"),("B","F"),("C","G"),("D","E"),
    ("E","F"),("E","J"),("F","K"),("F","G"),
    ("G","H"),("G","L"),("I","J"),("J","N"),
    ("J","K"),("K","O"),("K","L"),("L","M"),
]

for n1, n2 in connections:
    d = manhattan(n1, n2)
    graph[n1][n2] = d
    graph[n2][n1] = d


def astar(start, goal, cars):

    open_set = []
    heapq.heappush(open_set, (0, start))

    came_from = {}
    g_score = {node: float("inf") for node in graph}
    g_score[start] = 0

    closed = set()

    while open_set:
        _, current = heapq.heappop(open_set)

        if current in closed:
            continue
        closed.add(current)

        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            return path[::-1]

        for neighbor in graph[current]:

            cost = graph[current][neighbor]

          
            for c in cars:
                if c.active:
                    if math.dist(nodes[neighbor]["pos"], (c.x, c.y)) < 40:
                        cost += 80

            
            for tl in traffic_lights:
                if tl.node == neighbor and tl.state == "red":
                    cost += 100

            new_g = g_score[current] + cost

            if new_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = new_g
                f = new_g + manhattan(neighbor, goal)
                heapq.heappush(open_set, (f, neighbor))

    return None

class Car:
    def __init__(self, auto=False):
        self.path = []
        self.index = 0
        self.x = 0
        self.y = 0
        self.max_speed = 2
        self.speed = 2
        self.active = False
        self.auto = auto
        self.wait = 0
        self.priority = random.random()

    def set_path(self, path):
        if not path:
            return
        self.path = path
        self.index = 0
        self.x, self.y = nodes[path[0]]["pos"]
        self.active = True

    def random_path(self, cars):
        start = random.choice(list(nodes.keys()))
        end = random.choice(list(nodes.keys()))
        if start != end:
            self.set_path(astar(start, end, cars))

    def avoid(self, cars):

        self.speed = self.max_speed

        for other in cars:
            if other == self or not other.active:
                continue

            d = math.dist((self.x, self.y), (other.x, other.y))

            if d < 25:

                if self.priority < other.priority:
                    self.speed = 0

                    if self.index > 0:
                        prev_node = self.path[self.index - 1]
                        px, py = nodes[prev_node]["pos"]

                        dx = px - self.x
                        dy = py - self.y
                        dist = math.hypot(dx, dy)

                        if dist > 0:
                            dx /= dist
                            dy /= dist
                            self.x += dx * 1.2
                            self.y += dy * 1.2
                    return

            elif d < 50:
                self.speed = self.max_speed * 0.5

    def can_move(self, target):
        for tl in traffic_lights:
            if tl.node == target and tl.state == "red":
                if math.dist((self.x,self.y), nodes[target]["pos"]) < 20:
                    return False
        return True

    def update(self, cars):

        if not self.active:
            return

        if self.index >= len(self.path) - 1:
            if self.auto:
                self.random_path(cars)
            return

        self.avoid(cars)

        if self.speed == 0:
            self.wait += 1
        else:
            self.wait = 0

     
        if self.auto and self.wait > 120:
          start = nearest_node(self.x, self.y)
          end = random.choice(list(nodes.keys()))
          new_path = astar(start, end, cars)

          if new_path:
              self.path = new_path
              self.index = 0

          self.wait = 0
        elif self.auto and self.wait > 30:
          start = nearest_node(self.x, self.y)
          end = self.path[-1]

          new_path = astar(start, end, cars)

          if new_path:
              self.path = new_path
              self.index = 0

          self.wait = 0
        if self.index >= len(self.path) - 1:
            return

        target = self.path[self.index + 1]
        target = self.path[self.index + 1]

        if not self.can_move(target):
            return

        tx, ty = nodes[target]["pos"]

        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)

        if dist < self.speed:
            self.x, self.y = tx, ty
            self.index += 1
        else:
            dx /= dist
            dy /= dist
            self.x += dx * self.speed
            self.y += dy * self.speed

    def draw(self):
        if self.active:
            color = (255,200,0) if not self.auto else (0,255,255)
            pygame.draw.circle(screen, color, (int(self.x), int(self.y)), 8)


node_list = list(nodes.keys())
start_i = 0
end_i = 1

start_node = node_list[start_i]
end_node = node_list[end_i]

path = None

car = Car(auto=False)
auto_cars = [Car(auto=True) for _ in range(6)]

all_cars = [car] + auto_cars

for c in auto_cars:
    c.random_path(all_cars)

btn_start = pygame.Rect(20,20,140,30)
btn_end = pygame.Rect(20,60,140,30)
btn_calc = pygame.Rect(20,100,140,30)

running = True

while running:

    screen.blit(map_img, (0,0))

    for n in graph:
        for nb in graph[n]:
            pygame.draw.line(screen,(180,180,180),
                             nodes[n]["pos"],
                             nodes[nb]["pos"],2)

    if path:
        for i in range(len(path)-1):
            pygame.draw.line(screen,(255,0,0),
                             nodes[path[i]]["pos"],
                             nodes[path[i+1]]["pos"],5)

    for n in nodes:
        pygame.draw.circle(screen,(0,0,255),nodes[n]["pos"],6)

    for tl in traffic_lights:
        tl.update()
        tl.draw()

    pygame.draw.rect(screen,(200,200,200),btn_start)
    pygame.draw.rect(screen,(200,200,200),btn_end)
    pygame.draw.rect(screen,(150,200,150),btn_calc)

    screen.blit(font.render(f"Origen: {start_node}",True,(0,0,0)),(25,25))
    screen.blit(font.render(f"Destino: {end_node}",True,(0,0,0)),(25,65))
    screen.blit(font.render("CALCULAR",True,(0,0,0)),(40,105))

    for c in all_cars:
        c.update(all_cars)
        c.draw()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            if btn_start.collidepoint(event.pos):
                start_i = (start_i + 1) % len(node_list)
                start_node = node_list[start_i]

            if btn_end.collidepoint(event.pos):
                end_i = (end_i + 1) % len(node_list)
                end_node = node_list[end_i]

            if btn_calc.collidepoint(event.pos):
                path = astar(start_node, end_node, all_cars)
                car.set_path(path)

    pygame.display.flip()
    clock.tick(60) 
pygame.quit()