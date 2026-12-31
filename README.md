I am Usman Malik, a Kubernetes consultant and cloud native architect with 15+ years in Linux, platform engineering and DevSecOps. I design and build private cloud and sovereign cloud platforms on bare metal Kubernetes for critical infrastructure operators and cloud providers. Virtual machines run next to containers, with KubeVirt, Proxmox VE and Cloud Hypervisor as open source alternatives to VMware. When a component breaks on the way, I fix it upstream as an open source contributor to Kubernetes, Talos Linux, OVN-Kubernetes and Ceph. My work also covers supply chain security with Sigstore, SLSA and SBOM, compliance for KRITIS, NIS2 and ISO 27001, and AI inference infrastructure on Kubernetes with vLLM, llm-d and DRA. I am available for 1:1 consulting.

<a href="https://www.immalik.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-website-dark.svg"><img alt="Usman Malik website immalik.com" src="assets/badge-website-light.svg"></picture></a> <a href="https://www.linkedin.com/in/imusmanmalik"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-linkedin-dark.svg"><img alt="Usman Malik on LinkedIn" src="assets/badge-linkedin-light.svg"></picture></a> <a href="https://x.com/iamusmanmalik"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-x-dark.svg"><img alt="Usman Malik on X" src="assets/badge-x-light.svg"></picture></a> <a href="https://www.immalik.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-consulting-dark.svg"><img alt="Available for 1:1 consulting" src="assets/badge-consulting-light.svg"></picture></a> <picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-languages-dark.svg"><img alt="Languages English, German, Urdu" src="assets/badge-languages-light.svg"></picture>

```yaml
name: Usman Malik
role: Kubernetes consultant and cloud native architect
experience: 15+ years in Linux/UNIX, cloud native and security
now: Senior platform engineer for a sovereign European public cloud
before:
  - Lead core architect, compute and virtualization, European transmission system operator
  - Cloud native platform architect, edge cloud provider
  - Tech lead platform and tech lead IT security, fintech
focus:
  - Private and sovereign cloud on bare metal Kubernetes
  - Virtualization on Kubernetes and open source VMware alternatives
  - L3 data center networking with BGP to the host, EVPN-VXLAN and ECMP
  - Kubernetes operators and controllers that run at scale
  - Supply chain security and compliance for KRITIS, NIS2 and ISO 27001
  - Confidential computing with confidential VMs and confidential containers
  - AI inference infrastructure on Kubernetes
  - Upstream work in Kubernetes, Talos Linux, OVN-Kubernetes and Ceph
talks:
  - 10 minutes from bare metal to KubeVirt, ContainerDays 2023
education: MSc Digital Investigation and Forensic Computing, University College Dublin
certifications:
  - CKS
  - CKA
  - CKAD
  - LFCE
  - LFCS
  - RHCE
community:
  - Red Hat Accelerator, 2023 to now
  - OpenTofu manifesto signatory
fun_fact: "I read RFCs, kernel changelogs and CVE feeds for fun."
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/racks-dark.svg">
  <img alt="Private cloud architecture by Usman Malik. A central plane with Git, CI/CD, a Harbor registry and identity feeds three racks that only pull from it. The racks hold a Kubernetes control plane, compute with KubeVirt, confidential VMs and GPU nodes, and Ceph storage on a leaf-spine BGP fabric. Markers show his upstream pull requests." src="assets/racks-light.svg">
</picture>

Open the diagram full size in [light](assets/racks-light.svg) or [dark](assets/racks-dark.svg) mode.

## How I work

- Product requirements and the roadmap come first, then the tools. A tool stays when it pays off for the business, the team can run it for years, and it fits the cost and energy budget. The stack in this README is what I use today, and it changes as the requirements change.
- Ownership runs from day 0 design through day 1 rollout to day 2 operations. Day 2 is where most of the work is, with upgrades, incidents, capacity planning and cost.
- Leading the architecture means writing the code for it too. That includes Kubernetes operators and controllers that run at scale, the pull requests that go with them, and the on-call rotation after the release.
- Inside the team, I write design docs with the engineers, agree on trade-offs with the product owners, and review code like any other team member.
- Security and observability go into the first design, because adding them later costs more. I have done bug bounty work and studied digital forensics, so I design with both the attacker and the incident responder in mind. Every component ships with its metrics, logs, traces and alerts.

## Upstream contributions

My upstream work covers Kubernetes, KubeVirt, Talos Linux, OVN-Kubernetes, Ceph and the Linux kernel. The diagram is the platform I build, and each green marker in it is a change listed here. This table has the merged ones.

| Rack | Component | What changed |
| :-- | :-- | :-- |
| **A** control plane | Kubernetes control plane | [Taint eviction reports deletion latency in seconds](https://github.com/kubernetes/kubernetes/pull/141742) |
|  | Kubernetes control plane | [Scheduler volumebinding no longer panics](https://github.com/kubernetes/kubernetes/pull/143949) when a CSIStorageCapacity has no capacity |
|  | GitOps | [kapp-controller default sync period is configurable](https://github.com/carvel-dev/kapp-controller/pull/1259) |
|  | Policy and supply chain | [Kubescape storage queues requests only after authentication](https://github.com/kubescape/storage/pull/537) and caps the number of queues |
|  | Policy and supply chain | [Kubescape host sensor caps file reads from paths that a process names](https://github.com/kubescape/node-agent/pull/1191) |
| **B** compute | GPU inference and batch | [DRA device taint eviction no longer counts terminating pods](https://github.com/kubernetes/kubernetes/pull/143790) |
|  | Node agent | [kubelet FileKeyRef parsing](https://github.com/kubernetes/kubernetes/pull/142665) handles optional files, empty values and whitespace |
|  | Node agent | [Kubernetes docs for env file syntax and optional FileKeyRef](https://github.com/kubernetes/website/pull/59013) |
|  | Pod network | [OVN-Kubernetes UDN host isolation degrades instead of failing node startup](https://github.com/ovn-kubernetes/ovn-kubernetes/pull/6735). The kubelet cgroup path is configurable, so it runs on hosts without systemd such as Talos |
|  | Pod network | [Fix CoreDNS image tag parsing in mcsapi-coredns-cfg](https://github.com/cilium/cilium/pull/50789) in cilium/cilium |
|  | BGP to the host | [bird2 starts in Talos maintenance mode](https://github.com/siderolabs/extensions/pull/1067), so a BGP-to-host node gets its address before the container runtime runs |
|  | Immutable OS | [yip partition growth no longer mixes sectors and bytes](https://github.com/mudler/yip/pull/257) on Kairos nodes |
|  | Immutable OS | [kairos-init tries the epel-release package first on RHEL](https://github.com/kairos-io/kairos-init/pull/327) |
|  | Immutable OS | [kairos-init drops python3-pynvim from Debian base packages](https://github.com/kairos-io/kairos-init/pull/150) |
|  | Immutable OS | [Talos cloud controller manager docs show the kubelet patch for Talos v1.14](https://github.com/siderolabs/talos-cloud-controller-manager/pull/377) |
|  | Immutable OS | [Handle node delete tombstones in node ipam](https://github.com/siderolabs/talos-cloud-controller-manager/pull/380) in siderolabs/talos-cloud-controller-manager |
|  | Immutable OS | [Do not retry 401, 403 and 404 in image cache](https://github.com/siderolabs/talos/pull/15291) in siderolabs/talos |
|  | Immutable OS | [Verify the key of an already open encrypted volume](https://github.com/siderolabs/talos/pull/15290) in siderolabs/talos |
|  | Linux kernel | Talos kernel builds with [`CONFIG_XFRM_INTERFACE`](https://github.com/siderolabs/pkgs/pull/1663) for route-based IPsec |
|  | Linux kernel | Talos kernel builds with [`CONFIG_NFT_SOCKET`](https://github.com/siderolabs/pkgs/pull/1625) for socket matching in nftables |
| **C** storage | Ceph | [ceph-csi Helm chart passes `POD_NAMESPACE`](https://github.com/ceph/ceph-csi/pull/5722), so the KMIP secret lookup for volume encryption finds its secret |
|  | Ceph | [Add affinity value for the operator deployment](https://github.com/rook/rook/pull/19116) in rook/rook |
|  | Ceph | [Restore the csi.createCsiOperatorResources value](https://github.com/rook/rook/pull/19062) in rook/rook |
|  | Ceph | [Use int for the length checks in DecomposeCSIID](https://github.com/ceph/ceph-csi/pull/6825) in ceph/ceph-csi |
|  | Replicated block | [Copy the node before adding a taint](https://github.com/piraeusdatastore/piraeus-ha-controller/pull/164) in piraeusdatastore/piraeus-ha-controller |
|  | Local NVMe | [Align plain manifests with helm chart](https://github.com/openebs/lvm-localpv/pull/574) in openebs/lvm-localpv |
|  | Local NVMe | [Note that deleted data stays on thick volumes](https://github.com/openebs/lvm-localpv/pull/572) in openebs/lvm-localpv |
| **Other upstream work** | collectd/collectd | [Let the kernel pick the netlink address.](https://github.com/collectd/collectd/pull/4788) |
|  | collectd/collectd | [Let the kernel pick the netlink address.](https://github.com/collectd/collectd/pull/4787) |
|  | spidernet-io/spiderpool | [Handle tombstones in informer delete handlers](https://github.com/spidernet-io/spiderpool/pull/5943) |
|  | kubernetes-sigs/cloud-provider-kind | [Handle tombstones in the Gateway delete handler](https://github.com/kubernetes-sigs/cloud-provider-kind/pull/509) |
|  | kubernetes/cloud-provider-aws | [Handle node tombstones in the delete handler](https://github.com/kubernetes/cloud-provider-aws/pull/1550) |
|  | prometheus-operator/prometheus-operator | [Validate regexp matchers in AlertmanagerConfig](https://github.com/prometheus-operator/prometheus-operator/pull/9071) |

<details>
<summary>In review (23)</summary>

| Rack | Component | What changed | State |
| :-- | :-- | :-- | :-- |
| **A** control plane | Kubernetes control plane | [Handle PVC tombstones in onPVCDelete](https://github.com/kubernetes/kubernetes/pull/144918) in kubernetes/kubernetes | <kbd>in review</kbd> |
|  | Kubernetes control plane | [Score a StorageClass whose CSIStorageCapacity reports no capacity](https://github.com/kubernetes/kubernetes/pull/144695) in kubernetes/kubernetes | <kbd>in review</kbd> |
|  | Bare metal provisioning | [Worker replica count can be set](https://github.com/spectrocloud-public/cluster-api-provider-maas/pull/121) in the Cluster API MAAS provider | <kbd>in review</kbd> |
|  | Bare metal provisioning | [Case-encode module paths in clusterctl goproxy requests](https://github.com/kubernetes-sigs/cluster-api/pull/14642) in kubernetes-sigs/cluster-api | <kbd>in review</kbd> |
|  | Secrets and PKI | [Reset the FileCertificateSource failure count after a good reload](https://github.com/cert-manager/cert-manager/pull/9755) in cert-manager/cert-manager | <kbd>in review</kbd> |
| **B** compute | GPU inference and batch | [DRA scheduler skips the extended resource claim on device plugin nodes](https://github.com/kubernetes/kubernetes/pull/144341) | <kbd>in review</kbd> |
|  | VMs and microVMs | [Bug report](https://github.com/kubevirt/kubevirt/issues/19782) and [fix](https://github.com/kubevirt/kubevirt/pull/19783) for a KubeVirt live migration that fails on the way back to its source node | <kbd>in review</kbd> |
|  | VMs and microVMs | [Virt-controller, virt-operator: handle tombstones in the remaining delete handlers](https://github.com/kubevirt/kubevirt/pull/20657) in kubevirt/kubevirt | <kbd>in review</kbd> |
|  | VMs and microVMs | [Handle tombstones in the ResourceQuota delete handler](https://github.com/kubevirt/kubevirt/pull/20339) in kubevirt/kubevirt | <kbd>in review</kbd> |
|  | VMs and microVMs | [Match launcher pods of VMIs with long names](https://github.com/kubevirt/kubevirt/pull/20338) in kubevirt/kubevirt | <kbd>in review</kbd> |
|  | Node agent | [kubelet uses the last definition of a duplicated key in env files](https://github.com/kubernetes/kubernetes/pull/143947) | <kbd>in review</kbd> |
|  | Pod network | [Return lookup errors from predicate deletes](https://github.com/ovn-kubernetes/ovn-kubernetes/pull/7519) in ovn-kubernetes/ovn-kubernetes | <kbd>in review</kbd> |
|  | Linux kernel | [xfrm uses software GSO for inner tunnels](https://lore.kernel.org/netdev/?q=%22use+software+GSO+for+inner+tunnels%22) when the device has no crypto offload | <kbd>posted to netdev</kbd> |
| **C** storage | Ceph | [Return an error when the mds scale down fails](https://github.com/rook/rook/pull/19059) in rook/rook | <kbd>in review</kbd> |
|  | Ceph | [Handle get errors when scaling mds deployments](https://github.com/rook/rook/pull/19050) in rook/rook | <kbd>in review</kbd> |
|  | Local NVMe | [Clear a LocalPV-LVM volume on delete](https://github.com/openebs/openebs/pull/4394) in openebs/openebs | <kbd>in review</kbd> |
|  | Local NVMe | [Add wipeOnDelete storage class parameter](https://github.com/openebs/lvm-localpv/pull/573) in openebs/lvm-localpv | <kbd>in review</kbd> |
|  | Backup | [csi-provisioner starts the snapshot finalizer sweep once the VolumeSnapshot API is served](https://github.com/kubernetes-csi/external-provisioner/pull/1628) | <kbd>in review</kbd> |
| **Other upstream work** | purpleidea/mgmt | [Let the kernel pick the netlink address](https://github.com/purpleidea/mgmt/pull/1025) | <kbd>in review</kbd> |
|  | USBGuard/usbguard | [Let the kernel pick the netlink address](https://github.com/USBGuard/usbguard/pull/715) | <kbd>in review</kbd> |
|  | libreswan/libreswan | [Let the kernel pick the netlink address](https://github.com/libreswan/libreswan/pull/3256) | <kbd>in review</kbd> |
|  | kubernetes/ingress-gce | [Handle tombstones in Ingress and Node delete handlers](https://github.com/kubernetes/ingress-gce/pull/3398) | <kbd>in review</kbd> |
|  | OpenKMIP/PyKMIP | [Allow the server to bind to an IPv6 address](https://github.com/OpenKMIP/PyKMIP/pull/745) | <kbd>in review</kbd> |

</details>

## Platform engineering stack, from bare metal Kubernetes to AI inference

These are the tools I reach for today. The requirement picks the tool, so the list keeps moving.

- Bare metal cloud with Metal3, Ironic, Cluster API, MAAS, Tinkerbell and Redfish.
- Sovereign cloud building blocks from NeoNephos, including the IronCore metal-operator, and Cozystack for European digital sovereignty.
- Host operating systems such as Talos Linux, Kairos, Flatcar, bootc, Red Hat Enterprise Linux, Ubuntu and SUSE, down to the Linux kernel with eBPF, nftables and IPsec/XFRM.
- Virtualization, microVMs and VMware alternatives with KubeVirt, Proxmox VE, Incus, Cloud Hypervisor, Firecracker, Flintlock, KVM, Kata Containers and Forklift.
- Data center networking with BGP to the host, unnumbered BGP, ECMP, EVPN/VXLAN, BIRD and FRR, from underlay to overlay design.
- Load balancers and API gateways, from HAProxy, Envoy, LoxiLB, MetalLB and Katran to Gateway API with Envoy Gateway, kgateway, Kong, Traefik, APISIX and Emissary-ingress.
- Kubernetes and operators with DRA, Kueue, kubebuilder, controller-runtime, OVN-Kubernetes, kube-ovn, Cilium and Multus.
- Multi-cluster and fleets with Karmada, Clusternet, k0smotron, k0rdent, Kamaji, Rancher, Fleet and Cluster API.
- Zero trust networking with Istio, Linkerd, Cilium service mesh, Kuma and Kmesh, using mTLS and SPIFFE/SPIRE workload identity.
- Identity and access through Keycloak, Authentik, Authelia, Teleport, OpenZiti and SpiceDB.
- Storage and databases on Ceph, Rook, LINSTOR, Garage, SeaweedFS, CloudNativePG, TimescaleDB, Redis, Valkey and Velero.
- Streaming and messaging on Kafka, NATS, Redpanda, Pulsar and RabbitMQ.
- GitOps and platform engineering with Argo CD, Flux, kro, Carvel, Crossplane, OpenTofu and Backstage, fed by Git and OCI registry mirrors such as GitLab and Harbor.
- CI/CD pipelines in GitHub Actions, GitLab CI, Jenkins, Tekton and Earthly.
- Supply chain security with Sigstore, Cosign, SLSA, in-toto attestations, SBOMs from Syft, Trivy, Kyverno, OPA Gatekeeper, SOPS and OWASP practices.
- Runtime security and confidential computing with Falco, Tetragon, eBPF profiling and gVisor, confidential VMs on AMD SEV-SNP and Intel TDX, Confidential Containers, Kata Containers and Constellation, plus secrets in HashiCorp Vault and OpenBao.
- Compliance work for KRITIS, NIS2, ISO 27001 and BSI IT-Grundschutz.
- Observability with OpenTelemetry, Prometheus, VictoriaMetrics, Mimir, Grafana, Loki, Tempo, Jaeger, Pyroscope, Fluent Bit, Fluentd, Vector and Perses.
- Chaos engineering and resilience tests with Chaos Mesh, LitmusChaos and Chaos Toolkit.
- AI inference infrastructure with vLLM, llm-d, KServe, the Gateway API Inference Extension, the NVIDIA GPU Operator, DRA for GPUs on Kubernetes and MCP.
- Public cloud on AWS, Azure, GCP, OVHcloud, Hetzner and Equinix Metal, next to private cloud.

I write Go, Rust, Python and Bash.

## Security research and forensics

I hold an MSc in Digital Investigation and Forensic Computing and the CKS certification. I have done bug bounty work, penetration tests and threat modeling, and I was tech lead IT security at a fintech.

```bash
$ whoami --security

Architect            # private cloud and platforms for critical infrastructure
Bug Bounty Hunter    # responsible disclosure across web and infra targets
Pentester            # network, host, cloud, container and Kubernetes hardening
Digital Forensics    # incident response, container and host forensics, eDiscovery
Threat Modeling      # STRIDE, attack surface mapping, zero trust architectures
DevSecOps Engineer   # shift-left CI/CD with SAST, DAST, secret and IaC scanning,
                     # image signing (Sigstore, Cosign), SLSA provenance, SBOM (CycloneDX, SPDX),
                     # admission control (Kyverno, OPA Gatekeeper), runtime (Falco, Tetragon)
Compliance           # ISO 27001, VDS 3473, BSI IT-Grundschutz, NIS2, KRITIS,
                     # ISMS lead, audit prep, risk assessments, SoA, control mapping
```

## Open source I maintain

| Project | Use it when | What you get |
| :-- | :-- | :-- |
| [cloudnative-pg-timescaledb-postgis-containers](https://github.com/imusmanmalik/cloudnative-pg-timescaledb-postgis-containers) | A CloudNativePG cluster needs TimescaleDB and PostGIS in one image | Operand images for each Postgres major, smoke-tested in CI. 70 stars |
| [cert-manager-mixin](https://github.com/imusmanmalik/cert-manager-mixin) | You run cert-manager and monitor with Prometheus | Alerts and Grafana dashboards, listed on [monitoring.mixins.dev](https://monitoring.mixins.dev/cert-manager/). 18 stars |
| [randomizer](https://github.com/imusmanmalik/randomizer) | Go code needs random values from `crypto/rand` | A small Go library. 33 stars |

## Activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stats-dark.svg">
  <img alt="GitHub activity of Usman Malik. 57 pull requests merged in 38 upstream projects and 2,339 contributions in the last year. Top languages by contribution are Go 55%, Shell 13%, Python 9%." src="assets/stats-light.svg">
</picture>

<picture>
  <source media="(min-width: 601px) and (prefers-color-scheme: dark)" srcset="https://imusmanmalik.github.io/imusmanmalik/heal-dark.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://imusmanmalik.github.io/imusmanmalik/heal-dark-small.svg">
  <source media="(max-width: 600px)" srcset="https://imusmanmalik.github.io/imusmanmalik/heal-light-small.svg">
  <img alt="GitHub contribution graph of Usman Malik where days fail and heal, drawn by mendgraph" src="https://imusmanmalik.github.io/imusmanmalik/heal-light.svg">
</picture>

Drawn by [mendgraph](https://github.com/imusmanmalik/mendgraph), my own action for a contribution graph that heals itself.

## Kubernetes consulting for private and sovereign cloud

I take 1:1 consulting on bare metal Kubernetes, KubeVirt and VMware exits, sovereign cloud architecture and platform security under NIS2 and KRITIS. Send the problem in two lines through [immalik.com](https://www.immalik.com/) or [LinkedIn](https://www.linkedin.com/in/imusmanmalik).

If my open source work helps you, you can [sponsor it on GitHub](https://github.com/sponsors/imusmanmalik).
