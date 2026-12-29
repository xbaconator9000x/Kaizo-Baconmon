from pathlib import Path
import os,subprocess,sys,urllib.parse
root=Path(__file__).parent.resolve();p=root/'toolchain';jdk=next((p/'jdk').iterdir());env=os.environ.copy();env['TAR_OPTIONS']='--no-same-owner';env['JAVA_HOME']=str(jdk);env['ANDROID_HOME']=str(p/'android-sdk');env['JAVA_TOOL_OPTIONS']='-Djavax.net.ssl.trustStore=/etc/ssl/certs/java/cacerts';proxy=urllib.parse.urlparse(env['HTTPS_PROXY']);project=root/'android-project'
local=project/'local.properties';local.write_text('sdk.dir='+env['ANDROID_HOME']+'\n')
cmd=[str(p/'gradle/gradle-8.4/bin/gradle'),'--no-daemon','--max-workers=3','-Dorg.gradle.java.home='+str(jdk),'-Dhttps.proxyHost='+proxy.hostname,'-Dhttps.proxyPort='+str(proxy.port),'-Dhttp.proxyHost='+proxy.hostname,'-Dhttp.proxyPort='+str(proxy.port),'-Djavax.net.ssl.trustStore=/etc/ssl/certs/java/cacerts']+sys.argv[1:]
raise SystemExit(subprocess.call(cmd,cwd=project,env=env))
