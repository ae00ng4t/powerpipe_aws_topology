#!/usr/bin/env python3
import sqlite3
import json

def setup_database(conn):
    cursor = conn.cursor()
    
    # Create mock aws_vpc table
    cursor.execute("""
        CREATE TABLE aws_vpc (
            vpc_id TEXT PRIMARY KEY,
            tags TEXT,       -- JSON
            region TEXT,
            account_id TEXT,
            cidr_block TEXT
        )
    """)
    
    # Create mock aws_vpc_peering_connection table
    cursor.execute("""
        CREATE TABLE aws_vpc_peering_connection (
            id TEXT PRIMARY KEY,
            requester_vpc_id TEXT,
            accepter_vpc_id TEXT,
            status_code TEXT
        )
    """)
    conn.commit()

def insert_mock_data(conn):
    cursor = conn.cursor()
    
    # Insert VPCs
    vpcs = [
        ('vpc-1', '{"Name": "Prod VPC"}', 'us-east-1', '123456789012', '10.0.0.0/16'),
        ('vpc-2', '{"Name": "Dev VPC"}', 'us-east-1', '123456789012', '10.1.0.0/16'),
        ('vpc-3', '{"Name": "Shared Services"}', 'us-east-1', '123456789012', '10.2.0.0/16'),
        ('vpc-isolated', '{"Name": "Isolated VPC"}', 'us-west-2', '123456789012', '192.168.0.0/16')
    ]
    cursor.executemany("INSERT INTO aws_vpc VALUES (?, ?, ?, ?, ?)", vpcs)
    
    # Insert Peerings
    peerings = [
        ('pcx-1', 'vpc-1', 'vpc-3', 'active'),   # Prod <-> Shared
        ('pcx-2', 'vpc-2', 'vpc-3', 'active'),   # Dev <-> Shared
        # No peering for vpc-isolated
    ]
    cursor.executemany("INSERT INTO aws_vpc_peering_connection VALUES (?, ?, ?, ?)", peerings)
    conn.commit()

def run_queries(conn):
    cursor = conn.cursor()
    
    print("Testing Node Query (VPCs)...")
    # Using json_extract for SQLite to simulate ->> operator simplistically for 'tags ->> Name'
    # real query: tags ->> 'Name'
    # mock query: json_extract(tags, '$.Name')
    
    node_sql = """
        select
          vpc_id as id,
          json_extract(tags, '$.Name') as title,
          'vpc' as category,
          json_object(
            'region', region,
            'account_id', account_id,
            'cidr', cidr_block
          ) as properties
        from
          aws_vpc
    """
    cursor.execute(node_sql)
    nodes = cursor.fetchall()
    print(f"Found {len(nodes)}/4 nodes.")
    for n in nodes:
        print(f"  - Node: {n}")
        
    print("\nTesting Edge Query (Peerings)...")
    edge_sql = """
        select
            id,
            requester_vpc_id as from_id,
            accepter_vpc_id as to_id,
            status_code as title,
            'peering' as category
        from
            aws_vpc_peering_connection
    """
    cursor.execute(edge_sql)
    edges = cursor.fetchall()
    print(f"Found {len(edges)}/2 edges.")
    for e in edges:
        print(f"  - Edge: {e}")

    # Validation
    node_ids = {n[0] for n in nodes}
    expected_ids = {'vpc-1', 'vpc-2', 'vpc-3', 'vpc-isolated'}
    if node_ids != expected_ids:
        print(f"FAIL: Missing or extra nodes. Content: {node_ids}")
        return False
        
    edge_pairs = {(e[1], e[2]) for e in edges}
    expected_pairs = {('vpc-1', 'vpc-3'), ('vpc-2', 'vpc-3')}
    if edge_pairs != expected_pairs:
        print(f"FAIL: Missing or extra edges. Content: {edge_pairs}")
        return False
        
    print("\nSUCCESS: Topology matches expected mock data.")
    return True

if __name__ == '__main__':
    conn = sqlite3.connect(':memory:')
    setup_database(conn)
    insert_mock_data(conn)
    success = run_queries(conn)
    conn.close()
    if not success:
        exit(1)
