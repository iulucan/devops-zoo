ARG JENKINS_BASE=jenkins/jenkins:2.580.2-lts-jdk21

FROM ${JENKINS_BASE} AS controller
COPY --chown=jenkins:jenkins plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --latest=false --plugin-file /usr/share/jenkins/ref/plugins.txt
USER root
RUN mkdir -p /agent-config && chown jenkins:jenkins /agent-config
COPY --chown=jenkins:jenkins bootstrap.groovy /usr/share/jenkins/ref/init.groovy.d/10-lab.groovy.override
USER jenkins

FROM ${JENKINS_BASE} AS agent
USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 unzip \
    && rm -rf /var/lib/apt/lists/* \
    && unzip -p /usr/share/jenkins/jenkins.war 'WEB-INF/lib/remoting-*.jar' > /usr/local/share/agent.jar \
    && test -s /usr/local/share/agent.jar \
    && mkdir -p /home/jenkins/agent \
    && chown jenkins:jenkins /home/jenkins/agent
USER jenkins
WORKDIR /home/jenkins/agent
