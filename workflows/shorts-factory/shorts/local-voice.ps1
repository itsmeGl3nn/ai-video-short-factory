param([string] $Directory, [switch] $Checking)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
# Collect on the synthesizer callbacks. A PowerShell event queue can lag behind the WAV.
Add-Type -ReferencedAssemblies ([System.Speech.Synthesis.SpeechSynthesizer].Assembly.Location), 'System.Collections','System.Threading','System.ComponentModel.Primitives','System.ComponentModel.EventBasedAsync' -TypeDefinition @'
using System;
using System.Speech.Synthesis;
using System.Speech.AudioFormat;
using System.Collections.Generic;
using System.Threading;
public static class SpeechTake {
    public class Mark { public int pos; public double t; }
    public static Mark[] Capture(SpeechSynthesizer voice, string path, string line) {
        var marks = new List<Mark>();
        using (var done = new ManualResetEventSlim(false)) {
            Exception error = null;
            EventHandler<SpeakProgressEventArgs> word = (o,e) => {
                lock(marks) marks.Add(new Mark {pos=e.CharacterPosition, t=e.AudioPosition.TotalSeconds});
            };
            EventHandler<SpeakCompletedEventArgs> end = (o,e) => {error=e.Error; done.Set();};
            voice.SpeakProgress += word;
            voice.SpeakCompleted += end;
            try {
                // Match the engine's progress clock to the PCM stream explicitly.
                voice.SetOutputToWaveFile(path, new SpeechAudioFormatInfo(
                    16000, AudioBitsPerSample.Sixteen, AudioChannel.Mono));
                voice.SpeakAsync(line);
                if (!done.Wait(30000)) throw new TimeoutException("Speech did not finish.");
                if (error != null) throw error;
                lock(marks) return marks.ToArray();
            } finally {
                voice.SpeakProgress -= word;
                voice.SpeakCompleted -= end;
                voice.SetOutputToNull();
            }
        }
    }
}
'@
$voice = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $voice.SelectVoiceByHints([System.Speech.Synthesis.VoiceGender]::NotSet,[System.Speech.Synthesis.VoiceAge]::NotSet,0,[cultureinfo]'en-US')
    $voice.Rate = 1
    if ($Checking) {
        $cast = (Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $Directory 'config.json') | ConvertFrom-Json).cast
    }
    $scriptData = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $Directory '02_script.json') | ConvertFrom-Json
    if ($scriptData.niche -eq 'prime-debate') {
        # Faster courtside commentary.
        $voice.Rate = 2
    }
    foreach ($beat in $scriptData.beats) {
        if ($scriptData.niche -eq 'football-speed') {
            $voice.Rate = if ($beat.action -in 'cut','touch','test','vote') { 2 } else { 1 }
            if ('header' -in $scriptData.beats.action -and $beat.action -in 'kickoff','peak','header','switch','feint','leap') {
                $voice.Rate = 2
            }
            if ($scriptData.beats[0].action -eq 'ronaldo') {
                $voice.Rate = if ($beat.action -in 'winner','cut','ask') { 1 } else { 2 }
            }
        }
        if ($Checking) {
            $voice.SelectVoice($cast.($beat.speaker))
            $voice.Rate = if ($beat.speaker -eq 'Mr. Fee') { 0 } else { 1 }
        }
        $file = Join-Path $Directory "assets/audio/$($beat.id)"
        $starts = [SpeechTake]::Capture($voice,"$file.wav",$beat.line)
        if (!$starts.Count) { throw "Missing speech timings for $($beat.id)" }
        @{voice=$voice.Voice.Name; starts=$starts} | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 -LiteralPath "$file.json"
    }
} finally { $voice.Dispose() }


