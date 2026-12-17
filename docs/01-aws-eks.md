# 01 — AWS + EKS + Terraform (fundação)

## Conceitos-chave
- **VPC**: rede isolada. Use subnets públicas (LB) e privadas (nodes/pods).
- **EKS**: control plane gerenciado pela AWS; você gerencia nodes/workloads (ou usa Fargate).
- **Node group gerenciado**: AWS cuida do ciclo de vida das instâncias EC2.
- **IRSA**: associa IAM Role a ServiceAccount do Kubernetes (princípio do menor privilégio).
- **Terraform**: estado declarativo; `plan` mostra diff, `apply` aplica, `destroy` remove.

## Arquitetura do lab (terraform/)
- VPC com 2 AZs, subnets públicas e privadas
- NAT Gateway para saída dos nodes privados
- EKS cluster + managed node group
- ECR repository para imagens da aplicação
- Tags padrão para governança/custo

Veja os arquivos:
- `terraform/providers.tf` — providers e versões
- `terraform/variables.tf` — variáveis
- `terraform/main.tf` — VPC, EKS, ECR
- `terraform/outputs.tf` — outputs úteis

## Passo a passo (execução real)
```bash
cd terraform
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out tfplan
terraform apply tfplan

# configurar kubectl
aws eks update-kubeconfig --region us-east-1 --name sre-lab-eks
kubectl get nodes
```

## Exercícios
1. **Leitura de código:** identifique no `main.tf` onde as subnets privadas são usadas pelos nodes.
2. **Segurança:** explique por que os nodes ficam em subnet privada.
3. **Custo:** o que acontece com o custo se você aumentar `desired_size` do node group?
4. **Evolução:** adicione uma variável `environment` e inclua na tag padrão.
5. **Segurança:** adicione uma policy para bloquear criação de bucket S3 público (discussão: onde aplicar — SCP, Config, pipeline?).

## Troubleshooting comum
- `UnauthorizedOperation`: falta permissão IAM.
- Nodes `NotReady`: verifique CNI, security groups, rota para NAT/endpoint.
- `terraform state lock`: outro apply em andamento ou lock preso (use com cuidado).

## Checklist de fixação
- [ ] Consigo explicar o fluxo: Internet -> ALB (public) -> Service/Ingress -> Pod (private)
- [ ] Sei o que o Terraform state guarda e por que não versionar sem proteção
- [ ] Sei diferença entre `terraform plan` e `apply`
- [ ] Sei como o kubeconfig aponta para o cluster EKS
- [ ] Sei pelo menos 3 controles de segurança de rede na AWS (SG, NACL, subnets privadas)

![](terraform-canvas%20(1).png)