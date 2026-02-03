mod "aws_topology" {
  title         = "AWS Network Topology"
  description   = "Visualizes AWS VPC network topology and peering connections"
  
  require {
    plugin "aws" {
      min_version = "0.1.0"
    }
  }
}
