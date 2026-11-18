param([Parameter(Mandatory=$true)][string]$Text, [Parameter(Mandatory=$true)][string]$Audio)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$speaker = [System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
    $voice = $speaker.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.TwoLetterISOLanguageName -eq 'zh' } | Select-Object -First 1
    if (-not $voice) { throw 'A Chinese Windows text-to-speech voice is required.' }
    $speaker.SelectVoice($voice.VoiceInfo.Name)
    $speaker.Rate = 1
    $speaker.SetOutputToWaveFile($Audio)
    $speaker.Speak([IO.File]::ReadAllText($Text, [Text.Encoding]::UTF8))
} finally {
    $speaker.Dispose()
}
