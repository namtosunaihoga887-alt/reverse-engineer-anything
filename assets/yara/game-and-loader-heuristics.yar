/*
  Defensive starter heuristics for suspicious game-related files: fake cheat
  loaders, trojaned mods and dropper scripts. These are SCORING AIDS for triage,
  not verdicts. Each rule needs several independent indicators; legitimate
  forensic, backup, password-manager and admin tools can match some of them.

  Packed samples hide strings. PyInstaller compresses its Python modules, so
  run rules against extracted members (pyc/script files), not only the carrier
  executable. Tune on a clean corpus before relying on any rule.

  Run with the REA inspect_yara_matches tool (file plus rule_paths) or the
  yara command. Never execute the sample to test a rule.
*/

rule HEUR_Browser_Credential_Store_Plus_Exfil_Channel
{
    meta:
        description = "Several browser credential/profile store references plus a webhook or bot-API exfiltration channel string"
        confidence = "medium-low"
        scope = "any file, ideally extracted script or pyc members"
        severity = "triage"
        false_positives = "browser data tools, backup utilities, forensic tools"
        version = "1"

    strings:
        $cred1 = "Google\\Chrome\\User Data" ascii wide nocase
        $cred2 = "Microsoft\\Edge\\User Data" ascii wide nocase
        $cred3 = "BraveSoftware\\Brave-Browser" ascii wide nocase
        $cred4 = "Mozilla\\Firefox\\Profiles" ascii wide nocase
        $cred5 = "Login Data" ascii wide
        $cred6 = "Local State" ascii wide
        $cred7 = "logins.json" ascii wide nocase
        $hook1 = "discord.com/api/webhooks/" ascii wide nocase
        $hook2 = "discordapp.com/api/webhooks/" ascii wide nocase
        $hook3 = "api.telegram.org/bot" ascii wide nocase

    condition:
        filesize < 50MB and 3 of ($cred*) and 1 of ($hook*)
}

rule HEUR_Messaging_App_Token_Store_Plus_Exfil_Channel
{
    meta:
        description = "References to chat-client local token storage locations plus a webhook or bot-API exfiltration channel string"
        confidence = "medium-low"
        scope = "any file, ideally extracted script or pyc members"
        severity = "triage"
        false_positives = "chat client plugins, backup tools"
        version = "1"

    strings:
        $app1 = "discord\\Local Storage\\leveldb" ascii wide nocase
        $app2 = "discordcanary\\Local Storage\\leveldb" ascii wide nocase
        $app3 = "discordptb\\Local Storage\\leveldb" ascii wide nocase
        $app4 = "Local Storage\\leveldb" ascii wide nocase
        $hook1 = "discord.com/api/webhooks/" ascii wide nocase
        $hook2 = "discordapp.com/api/webhooks/" ascii wide nocase
        $hook3 = "api.telegram.org/bot" ascii wide nocase

    condition:
        filesize < 50MB and 2 of ($app*) and 1 of ($hook*)
}

rule HEUR_Defender_Exclusion_Plus_Download_Cradle_Script
{
    meta:
        description = "Script that adds antivirus exclusions or disables monitoring and also downloads or launches a payload"
        confidence = "medium"
        scope = "small .ps1/.bat/.cmd/.vbs/.js files"
        severity = "triage"
        false_positives = "admin and deployment scripts"
        version = "1"

    strings:
        $av1 = "Add-MpPreference" ascii wide nocase
        $av2 = "-ExclusionPath" ascii wide nocase
        $av3 = "DisableRealtimeMonitoring" ascii wide nocase
        $dl1 = "Invoke-WebRequest" ascii wide nocase
        $dl2 = "DownloadString" ascii wide nocase
        $dl3 = "DownloadFile" ascii wide nocase
        $dl4 = "bitsadmin" ascii wide nocase
        $dl5 = "curl " ascii wide nocase
        $run1 = "Start-Process" ascii wide nocase
        $run2 = "-WindowStyle Hidden" ascii wide nocase

    condition:
        filesize < 2MB and 1 of ($av*) and 1 of ($dl*) and 1 of ($run*)
}

rule INFO_PyInstaller_Carrier_Executable
{
    meta:
        description = "Executable that carries a PyInstaller archive. Informational routing aid: inventory the archive members next. Not a detection of malice."
        confidence = "informational"
        scope = "PE files"
        severity = "info"
        false_positives = "most legitimate PyInstaller applications"
        version = "1"

    strings:
        $mei = { 4D 45 49 0C 0B 0A 0B 0E }
        $py1 = "PyInstaller" ascii
        $py2 = "_MEIPASS" ascii

    condition:
        uint16(0) == 0x5A4D and $mei and 1 of ($py*)
}
