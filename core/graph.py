"""
หมวดหมู่: โครงสร้างข้อมูลกราฟและอัลกอริทึม

โมดูลนี้ประกอบด้วย:
- คลาส Graph สำหรับจัดเก็บและจัดการข้อมูลกราฟ
- Dijkstra's Algorithm สำหรับหาเส้นทางที่สั้นที่สุด
"""

import heapq
from typing import Dict, List, Tuple, Optional


class Graph:
    """
    คลาสสำหรับจัดการกราฟแบบไม่มีทิศทาง (Undirected Graph)
    
    Attributes:
        nodes (set): เซ็ตของจุดทั้งหมดในกราฟ
        edges (dict): dictionary ที่เก็บเส้นทาง {node: [(neighbor, distance, energy)]}
    """
    
    def __init__(self):
        """
        ฟังก์ชัน: สร้างกราฟเปล่า
        
        การทำงาน:
        - สร้าง set สำหรับเก็บจุด (nodes)
        - สร้าง dictionary สำหรับเก็บเส้นทาง (edges)
        """
        self.nodes = set()
        self.edges = {}  # {node: [(neighbor, distance, energy)]}
    
    def add_node(self, node: str):
        """
        ฟังก์ชัน: เพิ่มจุด (node) ในกราฟ
        
        Args:
            node (str): ชื่อของจุดที่ต้องการเพิ่ม
        
        การทำงาน:
        - เพิ่มจุดเข้าไปใน set ของ nodes
        - สร้าง list เปล่าสำหรับเก็บเส้นทางของจุดนี้
        """
        self.nodes.add(node)
        if node not in self.edges:
            self.edges[node] = []
    
    def add_edge(self, from_node: str, to_node: str, distance: float, energy: float):
        """
        ฟังก์ชัน: เพิ่มเส้นทาง (edge) ระหว่างสองจุด
        
        Args:
            from_node (str): จุดเริ่มต้น
            to_node (str): จุดปลายทาง
            distance (float): ระยะทางระหว่างสองจุด (กิโลเมตร)
            energy (float): พลังงานที่ใช้ในการเดินทาง (หน่วย)
        
        การทำงาน:
        - เพิ่มทั้งสองจุดเข้าในกราฟ (ถ้ายังไม่มี)
        - เพิ่มเส้นทางจาก from_node ไป to_node
        - เพิ่มเส้นทางจาก to_node ไป from_node (undirected graph)
        """
        self.add_node(from_node)
        self.add_node(to_node)
        self.edges[from_node].append((to_node, distance, energy))
        self.edges[to_node].append((from_node, distance, energy))  # undirected graph
    
    def dijkstra(self, start: str, end: str, optimize: str = 'distance') -> Tuple[Optional[List[str]], float, float]:
        """
        ฟังก์ชัน: หาเส้นทางที่สั้นที่สุดด้วย Dijkstra's Algorithm
        
        Args:
            start (str): จุดเริ่มต้น
            end (str): จุดหมายปลายทาง
            optimize (str): 'distance' หรือ 'energy' - เลือกว่าจะเพิ่มประสิทธิภาพอะไร
        
        Returns:
            tuple: (path, total_distance, total_energy)
                - path: ลำดับจุดที่ต้องผ่าน หรือ None ถ้าไม่พบเส้นทาง
                - total_distance: ระยะทางรวม
                - total_energy: พลังงานรวม
        
        การทำงานของอัลกอริทึม:
        1. ตรวจสอบว่าจุดเริ่มต้นและปลายทางมีอยู่ในกราฟ
        2. สร้าง Priority Queue เริ่มต้นด้วยจุดเริ่มต้น (cost=0)
        3. วนลูปจนกว่า Queue จะว่าง:
           - ดึงจุดที่มีต้นทุนต่ำที่สุดออกมา
           - ถ้าเคยเยี่ยมชมแล้ว ข้ามไป
           - ถ้าเป็นจุดหมาย คืนค่าเส้นทาง
           - ตรวจสอบจุดข้างเคียงทั้งหมด
           - คำนวณต้นทุนใหม่และใส่เข้า Queue
        4. ใช้ visited set เพื่อป้องกันการตรวจสอบจุดซ้ำ
        
        Time Complexity: O((V + E) log V) โดย V = จำนวนจุด, E = จำนวนเส้นทาง
        Space Complexity: O(V)
        """
        if start not in self.nodes or end not in self.nodes:
            return None, float('inf'), float('inf')
        
        # Priority queue: (cost, current_node, path, total_distance, total_energy)
        pq = [(0, start, [start], 0, 0)]
        visited = set()
        
        while pq:
            cost, current, path, total_dist, total_energy = heapq.heappop(pq)
            
            if current in visited:
                continue
            
            visited.add(current)
            
            if current == end:
                return path, total_dist, total_energy
            
            for neighbor, distance, energy in self.edges.get(current, []):
                if neighbor not in visited:
                    new_dist = total_dist + distance
                    new_energy = total_energy + energy
                    new_cost = new_dist if optimize == 'distance' else new_energy
                    new_path = path + [neighbor]
                    heapq.heappush(pq, (new_cost, neighbor, new_path, new_dist, new_energy))
        
        return None, float('inf'), float('inf')
    
    def get_all_nodes(self) -> List[str]:
        """
        ฟังก์ชัน: ดึงรายการจุดทั้งหมดในกราฟ
        
        Returns:
            list: รายการชื่อจุดทั้งหมด (เรียงตามตัวอักษร)
        
        การทำงาน:
        - แปลง set ของ nodes เป็น list
        - เรียงลำดับตามตัวอักษร
        """
        return sorted(list(self.nodes))
    
    def get_edges_from(self, node: str) -> List[Tuple[str, float, float]]:
        """
        ฟังก์ชัน: ดึงเส้นทางทั้งหมดจากจุดที่กำหนด
        
        Args:
            node (str): ชื่อจุดที่ต้องการดูเส้นทาง
        
        Returns:
            list: รายการ tuple ของ (neighbor, distance, energy)
        
        การทำงาน:
        - ค้นหาจุดใน dictionary ของ edges
        - คืนค่า list ของเส้นทาง หรือ list เปล่าถ้าไม่พบ
        """
        return self.edges.get(node, [])
    
    def remove_edge(self, from_node: str, to_node: str):
        """
        ฟังก์ชัน: ลบเส้นทางระหว่างสองจุด
        
        Args:
            from_node (str): จุดเริ่มต้น
            to_node (str): จุดปลายทาง
        
        การทำงาน:
        - ลบเส้นทางจาก from_node ไป to_node
        - ลบเส้นทางจาก to_node ไป from_node (undirected graph)
        - ถ้าจุดไม่มีเส้นทางเหลือ ให้ลบจุดออกจากกราฟ
        """
        if from_node in self.edges:
            self.edges[from_node] = [(n, d, e) for n, d, e in self.edges[from_node] 
                                     if n != to_node]
            if not self.edges[from_node]:
                del self.edges[from_node]
                self.nodes.discard(from_node)
        
        if to_node in self.edges:
            self.edges[to_node] = [(n, d, e) for n, d, e in self.edges[to_node] 
                                   if n != from_node]
            if not self.edges[to_node]:
                del self.edges[to_node]
                self.nodes.discard(to_node)
