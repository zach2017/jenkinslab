import jenkins.model.Jenkins
import hudson.model.*
import hudson.security.*
import hudson.slaves.*
import hudson.tasks.Shell
import java.nio.file.Files
import java.nio.file.attribute.PosixFilePermissions

def j = Jenkins.get()
j.setNumExecutors(0)
j.setSlaveAgentPort(-1)
def realm = new HudsonPrivateSecurityRealm(false)
def password = new File(System.getenv('ADMIN_FILE')).text.trim()
assert password.size() >= 24
if (User.getById('admin', false) == null) {
    realm.createAccount('admin', password)
}
j.setSecurityRealm(realm)
def auth = new FullControlOnceLoggedInAuthorizationStrategy()
auth.setAllowAnonymousRead(false)
j.setAuthorizationStrategy(auth)
j.save()

assert j.pluginManager.getPlugin('network-env')?.active
def checks = [
    java: '''java -version
CHECK_JOB_ENV=true gradle --offline --no-daemon -p /opt/sample test --rerun-tasks
''',
    python: '''python3 -c 'import os; assert os.environ["LAB_TEAM"]'
'''
]
checks.each { label, check ->
    String name = label + '-worker'
    if (j.getNode(name) == null) {
        def node = new DumbSlave(name, '/home/jenkins/agent', new JNLPLauncher(true))
        node.setNumExecutors(1)
        node.setMode(Node.Mode.NORMAL)
        node.setLabelString(label == 'java' ? 'java gradle' : 'python')
        j.addNode(node)
    }
    def dir = new File(System.getenv('PAIR_ROOT'), label)
    def temp = Files.createTempFile(dir.toPath(), 'pair', '.tmp',
        PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString('rw-------')))
    Files.writeString(temp, j.getComputer(name).getJnlpMac())
    Files.move(temp, new File(dir, 'secret').toPath(), java.nio.file.StandardCopyOption.REPLACE_EXISTING)
    String id = 'verify-' + label
    if (j.getItem(id) == null) {
        def job = j.createProject(FreeStyleProject, id)
        job.setAssignedLabel(j.getLabel(label))
        job.buildersList.add(new Shell('''#!/bin/sh
set -eu
test -n "$LAB_TEAM"
test -n "$LAB_STAGE"
test -n "$LAB_REVISION"
''' + check + '''printf 'ENV_OK %s %s %s %s\\n' "$NODE_NAME" "$LAB_TEAM" "$LAB_STAGE" "$LAB_REVISION"
'''))
        job.save()
    }
}
