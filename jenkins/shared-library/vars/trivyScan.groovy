/**
 * Exemplo de wrapper Groovy para scan de imagem com Trivy.
 * Uso:
 *   trivyScan(image: 'sre-lab-app:123', severity: 'HIGH,CRITICAL', failOnFindings: true)
 */
def call(Map config = [:]) {
  String image = config.image ?: error('image é obrigatório')
  String severity = config.severity ?: 'HIGH,CRITICAL'
  boolean failOnFindings = (config.failOnFindings != null) ? config.failOnFindings : true
  int exitCode = failOnFindings ? 1 : 0

  sh """
    set -e
    if ! command -v trivy >/dev/null 2>&1; then
      echo "Trivy não instalado; pulando scan (modo lab)."
      exit 0
    fi
    trivy image --severity ${severity} --exit-code ${exitCode} --no-progress ${image}
  """
}
