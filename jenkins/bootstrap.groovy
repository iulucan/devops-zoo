import hudson.model.Node
import hudson.model.BooleanParameterDefinition
import hudson.model.ParametersDefinitionProperty
import hudson.security.FullControlOnceLoggedInAuthorizationStrategy
import hudson.security.HudsonPrivateSecurityRealm
import hudson.security.csrf.DefaultCrumbIssuer
import hudson.slaves.DumbSlave
import hudson.slaves.EnvironmentVariablesNodeProperty
import hudson.slaves.JNLPLauncher
import hudson.slaves.RetentionStrategy
import jenkins.model.Jenkins
import org.jenkinsci.plugins.workflow.cps.CpsFlowDefinition
import org.jenkinsci.plugins.workflow.job.WorkflowJob

def jenkins = Jenkins.get()
def password = System.getenv('JENKINS_ADMIN_PASSWORD')
if (!password) {
    throw new IllegalStateException('JENKINS_ADMIN_PASSWORD is required')
}
jenkins.setNumExecutors(0)
jenkins.setSlaveAgentPort(-1) // WebSocket agent uses HTTP; no public agent TCP port.
def realm = new HudsonPrivateSecurityRealm(false)
realm.createAccount('iulucan', password)
jenkins.setSecurityRealm(realm)
def authorization = new FullControlOnceLoggedInAuthorizationStrategy()
authorization.setAllowAnonymousRead(false)
jenkins.setAuthorizationStrategy(authorization)
jenkins.setCrumbIssuer(new DefaultCrumbIssuer(true))
jenkins.setNoUsageStatistics(true)
jenkins.getGlobalNodeProperties().replaceBy([
    new EnvironmentVariablesNodeProperty(
        new EnvironmentVariablesNodeProperty.Entry('LAB_SOURCE_REVISION', System.getenv('LAB_SOURCE_REVISION') ?: 'local-worktree'))
])

def agent = jenkins.getNode('lab-agent')
if (agent == null) {
    def launcher = new JNLPLauncher()
    launcher.setWebSocket(true)
    agent = new DumbSlave('lab-agent', '/home/jenkins/agent', launcher)
    agent.setNumExecutors(1)
    agent.setLabelString('lab-agent')
    agent.setMode(Node.Mode.EXCLUSIVE)
    agent.setRetentionStrategy(new RetentionStrategy.Always())
    jenkins.addNode(agent)
}
def job = jenkins.getItem('lab-pipeline')
if (job == null) {
    job = jenkins.createProject(WorkflowJob.class, 'lab-pipeline')
}
job.setDefinition(new CpsFlowDefinition(new File('/lab/Jenkinsfile').text, true))
job.removeProperty(ParametersDefinitionProperty.class)
job.addProperty(new ParametersDefinitionProperty(
    new BooleanParameterDefinition('INJECT_FAILURE', false, 'Controlled test failure exercise')))
job.save()
jenkins.save()

def secret = new File('/agent-config/secret.tmp')
secret.text = jenkins.getComputer('lab-agent').getJnlpMac()
secret.setReadable(false, false)
secret.setReadable(true, true)
secret.setWritable(false, false)
secret.setWritable(true, true)
if (!secret.renameTo(new File('/agent-config/secret'))) {
    throw new IllegalStateException('Could not publish agent bootstrap secret')
}
println('Jenkins lab configured: authenticated UI, zero controller executors, one inbound agent, one pipeline')
