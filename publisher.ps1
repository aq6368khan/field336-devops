param([Parameter(Mandatory=$true)][string]$Version)
$ErrorActionPreference="Stop"
if($Version -notmatch '^[a-f0-9]{7,12}$'){throw 'Invalid revision'}
$w='jhome/workspace/Field336'
$dest="ubuntu@$(Get-Content work/host)"
$opts=@('-o','StrictHostKeyChecking=yes','-o','UserKnownHostsFile=work/known','-o','ConnectTimeout=10','-i','work/labkey')
$ready=ssh @opts $dest "cat $w/ready"
if($ready -ne $Version){throw 'Release mismatch'}
scp @opts "${dest}:$w/release.tar.gz" work/release.tar.gz
if($LASTEXITCODE){throw 'Transfer failed'}
$hash=ssh @opts $dest "sha256sum $w/release.tar.gz"
if(($hash -split ' ')[0] -ne (Get-FileHash work/release.tar.gz).Hash){throw 'Checksum mismatch'}
docker load -i work/release.tar.gz
if($LASTEXITCODE){throw 'Load failed'}
foreach($service in 'catalog','store','orders'){
  $image="ahmadhanifdhub/field336-${service}:$Version"
  docker push $image
  if($LASTEXITCODE){throw 'Registry rejected push'}
}
ssh @opts $dest "echo $Version > $w/published"

