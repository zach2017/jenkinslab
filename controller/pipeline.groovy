import jenkins.model.Jenkins
import org.jenkinsci.plugins.workflow.cps.CpsFlowDefinition
import org.jenkinsci.plugins.workflow.job.WorkflowJob

// This one lab job tracks the image's Jenkinsfile. Leave all user jobs alone.
def j = Jenkins.get()
def job = j.getItem('verify-network-pipeline')
if (job == null) {
    job = j.createProject(WorkflowJob, 'verify-network-pipeline')
    job.setDescription('Managed by the env-lab image. Copy this job to customize it.')
}
if (job instanceof WorkflowJob && job.description == 'Managed by the env-lab image. Copy this job to customize it.') {
    job.setDefinition(new CpsFlowDefinition(new File('/opt/lab/Jenkinsfile').getText('UTF-8'), true))
    job.save()
}
