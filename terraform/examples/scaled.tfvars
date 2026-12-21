environment = "dev"
services = {
  api    = { port = 8080, replicas = 2 }
  worker = { port = 9090, replicas = 1 }
}
