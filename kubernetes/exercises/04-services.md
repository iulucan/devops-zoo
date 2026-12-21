# 04 · Services, DNS and EndpointSlices

[Practice studio](README.md) · [Quick recall](quick-check.md)

> **Focus:** Trace client → Service → ready endpoint → application port.

Use the shared hub setup before commands. `k` is the scoped function defined there.
Question-only study needs no cluster. Do not apply the whole introductory project recursively.

## Predict before revealing

### K01-04.1 · What do port, targetPort and containerPort each mean?

<details>
<summary>Reveal explained answer</summary>

Service port is the port clients address. targetPort resolves to a backend port number or a named Pod port. containerPort declares metadata; it does not make the application listen or publish a host port. Here Service 8080 targets the named http port, which is 8080.

</details>

### K01-04.2 · Do labels on a Deployment object select Service traffic?

<details>
<summary>Reveal explained answer</summary>

A selector-based Service matches Pod labels in its namespace. Deployment metadata labels and Pod-template labels are distinct. Inspect the Pod labels that actually exist, then compare every Service selector key/value.

</details>

### K01-04.3 · Can a Service have a ClusterIP but no usable backend?

<details>
<summary>Reveal explained answer</summary>

Yes. Address allocation does not prove endpoints are ready or the application port works. Inspect discovery.k8s.io/v1 EndpointSlices labeled kubernetes.io/service-name=hello, including readiness conditions, addresses and resolved ports.

</details>

### K01-04.4 · How does a client in another namespace address hello?

<details>
<summary>Reveal explained answer</summary>

The short name hello normally resolves in the client’s own namespace. Use hello.<namespace> or its full cluster DNS name when appropriate. The DNS suffix is cluster configuration; do not hardcode cluster.local as a universal guarantee.

</details>

### K01-04.5 · Are NodePort numbers namespaced? What about Endpoints?

<details>
<summary>Reveal explained answer</summary>

Service objects are namespaced, but a NodePort number is allocated across the cluster. The introductory fixed port 30004 can collide. Prefer the operations ClusterIP lab. The legacy Endpoints API is deprecated since v1.33; use EndpointSlices for new diagnostics. Deprecated does not mean removed.

</details>

## Mini challenge

Run in the same Bash session as the hub setup:

```bash
k get service hello -o yaml
k get pods -l app.kubernetes.io/name=devops-hello --show-labels
k get endpointslices -l kubernetes.io/service-name=hello -o yaml
```

<details>
<summary>Expected observation and cleanup</summary>

Write the exact selector → Pod-label match and resolve targetPort http to 8080. Find ready endpoint addresses. These inspections do not themselves prove an HTTP request succeeded.

The hub owns final namespace cleanup. If a command fails, inspect its error; do not record the challenge as reproduced.

</details>

> [!TIP]
> For a named targetPort, inspect both the Service reference and the selected Pod’s port name; a familiar port number alone is insufficient.

## Official references

- [Service](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Endpoint slices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)
- [Dns pod service](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)

[← Station 03](03-controllers.md) · [Hub](README.md) · [Station 05 →](05-namespaces.md)
