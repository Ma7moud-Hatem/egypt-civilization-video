/**
 * إعدادات Remotion لموشن جرافيك النسخة الثانية.
 * المتصفح المحلي (لا تنزيل من الشبكة).
 */
import { Config } from "@remotion/cli/config";
import fs from "fs";

const LOCAL_SHELL = "/opt/pw-browsers/chromium_headless_shell";
if (fs.existsSync(LOCAL_SHELL)) {
  Config.setBrowserExecutable(LOCAL_SHELL);
}
Config.setRspack(true);
Config.setVideoImageFormat("png");
Config.setOverwriteOutput(true);
Config.setDefaultPremountInSeconds(2);
