# Reuse network-env in other jobs

Install network-env 1.1.0 once per Jenkins controller. The bundled controller includes it. Every build still inherits the shared LAB_ defaults. The optional step checks the variables a particular job depends on before it runs a command.

## Add to an existing Jenkinsfile

In the steps block of a stage with an agent, add this line and change the list to match the job.

```groovy
requireNetworkEnv 'LAB_TEAM, LAB_STAGE'
```

For example, this standalone Pipeline works on the lab's Python agent.

```groovy
pipeline {
    agent { label 'python' }
    stages {
        stage('Check settings') {
            steps {
                requireNetworkEnv 'LAB_STAGE'
                sh 'python3 -c "import os; assert os.environ.get(\'LAB_STAGE\')"'
            }
        }
    }
}
```

A scripted Pipeline can use the same step inside a node.

```groovy
node('gradle') {
    requireNetworkEnv 'LAB_TEAM, LAB_REVISION'
    sh 'gradle --version'
}
```

The plugin checks the effective environment for the current step. Job overrides count. A missing or blank value fails the build and identifies the key. Invalid names or empty list items also fail. The check prints no values and does not fetch a second file. Use the controller URL property for the shared source. The check is for configuration errors and cannot prove where a value came from.

## Upgrade the existing lab

Keep your existing project folder and its .local directory. Merge the new lab files into that folder. For kind run phases 01, 03, 04 and 05. Pass your existing custom address to 04 if applicable. For Compose run scripts/compose-up.sh with the same address. Schedule the restart between jobs.

The controller reads the bundled Jenkinsfile into the sandboxed verify-network-pipeline job on startup. Copy that job under a different name before editing it. The original managed job refreshes on restart. For Freestyle jobs, add the build step called Require network environment variables and enter the comma-separated names.

On a separate Jenkins controller, use Jenkins 2.504.3 or a newer compatible release with Pipeline, Pipeline Basic Steps and Declarative Pipeline. Configure -Dlab.env.url with your trusted HTTPS file first. Install dist/network-env.hpi through Manage Jenkins → Plugins → Advanced settings, restart and check that Network Environment 1.1.0 is active. Adjust agent labels and build commands for your installation. The lab's /opt/sample project only exists in the bundled worker images.

## Verify

The default scripts/05-test.sh run checks two Freestyle jobs and both managed Pipelines. To try the failure path in a copy, require LAB_ABSENT while that name is missing from the file. Check that the following command never runs. Restore the real list afterward.
