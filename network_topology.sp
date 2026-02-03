dashboard "network_topology" {
  title = "AWS Network Topology"

  graph {
    title = "VPC Peering Connections"
    type  = "graph"

    node {
      sql = <<-EOQ
        select
          vpc_id as id,
          tags ->> 'Name' as title,
          'vpc' as category,
          json_build_object(
            'region', region,
            'account_id', account_id,
            'cidr', cidr_block
          ) as properties
        from
          aws_vpc
      EOQ
    }

    edge {
      sql = <<-EOQ
        select
          id,
          requester_vpc_id as from_id,
          accepter_vpc_id as to_id,
          status_code as title,
          'peering' as category
        from
          aws_vpc_peering_connection
      EOQ
    }

    category "vpc" {
        title = "VPC"
        icon  = "cloud"
        color = "orange"
    }

    category "peering" {
        title = "Peering Connection"
        color = "grey"
    }
  }
}
