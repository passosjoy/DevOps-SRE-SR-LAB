/**
 * Exemplo de step de Shared Library para notificação.
 * Uso no Jenkinsfile (após configurar a shared library):
 *   @Library('sre-lab-lib') _
 *   notifySlack(status: currentBuild.currentResult, channel: '#devops')
 */
def call(Map config = [:]) {
  String status = config.status ?: 'UNKNOWN'
  String channel = config.channel ?: '#devops-alerts'
  String message = config.message ?: "Build ${env.JOB_NAME} #${env.BUILD_NUMBER} - ${status}"

  echo "[notifySlack] channel=${channel} message=${message}"

  // Exemplo real (requer plugin Slack):
  // slackSend(channel: channel, message: message, color: status == 'SUCCESS' ? 'good' : 'danger')
}
