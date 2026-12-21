environment = "dev"
services = {
  api    = { port = 8080, replicas = 1 }
  worker = { port = 9090, replicas = 1 }
}
