{
  config,
  lib,
  pkgs,
  ...
}: let
  cfg = config.mySystem.branding;
  emblem256 = ../../../assets/branding/ouros/ouros-emblem-256.png;
  emblem128 = ../../../assets/branding/ouros/ouros-emblem-128.png;
  bannerTxt = ../../../assets/branding/ouros/ouros-banner.txt;
  sprite56 = ../../../assets/branding/ouros/ouros-sprite-56.rgb;

  ourosPlymouthTheme = pkgs.stdenvNoCC.mkDerivation {
    pname = "ouros-plymouth-theme";
    version = "1.0.0";
    dontUnpack = true;
    installPhase = ''
      mkdir -p "$out/share/plymouth/themes/ouros"
      for frame in ${../../../assets/branding/ouros/spinner}/frame-*.png; do
        name=$(basename "$frame")
        cp "$frame" "$out/share/plymouth/themes/ouros/spinner-${"$"}{name#frame-}"
      done
      cp ${emblem256} "$out/share/plymouth/themes/ouros/logo.png"

      cat > "$out/share/plymouth/themes/ouros/ouros.plymouth" <<EOF
      [Plymouth Theme]
      Name=Ouros
      Description=Ouros Ouroboros Boot Splash
      ModuleName=script

      [script]
      ImageDir=$out/share/plymouth/themes/ouros
      ScriptFile=$out/share/plymouth/themes/ouros/ouros.script
      EOF

      cat > "$out/share/plymouth/themes/ouros/ouros.script" <<'SCRIPT'
      Window.SetBackgroundTopColor(0.05, 0.06, 0.07);
      Window.SetBackgroundBottomColor(0.05, 0.06, 0.07);
      width = Window.GetWidth() - 160;
      height = Window.GetHeight();
      font = "Monospace 11";
      step = Image.Text("Ag",1,1,1,1,font).GetHeight() + 3;
      count = 0;
      while (count < 40 && (count + 1) * step <= height - 64) {
        rows[count] = Sprite();
        rows[count].SetPosition(16, 8 + count * step, 1);
        count++;
      }

      fun log_line(line) {
        if (!line || count < 1 || width < 1) return;
        image = Image.Text(line,0.88,0.91,0.95,1,font);
        if (image.GetWidth() > width)
          image = image.Crop(0,0,width,step);
        for (i = 0; i < count - 1; i++) {
          global.lines[i] = lines[i+1];
          if (lines[i]) rows[i].SetImage(lines[i]);
        }
        global.lines[count-1] = image;
        rows[count-1].SetImage(image);
      }
      Plymouth.SetUpdateStatusFunction(log_line);
      Plymouth.SetMessageFunction(log_line);

      x = Window.GetWidth() - 124;
      for (i = 0; i < 16; i++) {
        prefix = "";
        if (i < 10) prefix = "0";
        frames[i] = Image("spinner-" + prefix + i + ".png");
      }
      spinner = Sprite(frames[0]);
      spinner.SetPosition(x,16,2);
      label = Image.Text("OUROS " + Plymouth.GetMode(),0.2,0.83,0.6,1,"Monospace 9");
      if (label.GetWidth() > 120) label = label.Scale(120,label.GetHeight());
      hud = Sprite(label);
      hud.SetPosition(x,116,2);
      ticks = 0;
      fun refresh_callback() {
        global.ticks = (ticks + 1) % 80;
        spinner.SetImage(frames[Math.Int(ticks / 5)]);
      }
      Plymouth.SetRefreshFunction(refresh_callback);

      password = Sprite();
      password.SetPosition(16,height-40,3);
      fun display_password_callback(prompt, bullets) {
        dots = "";
        for (i = 0; i < bullets; i++) dots = dots + "•";
        image = Image.Text(prompt + "  " + dots,0.88,0.91,0.98,1,font);
        if (image.GetWidth() > Window.GetWidth()-32)
          image = image.Scale(Window.GetWidth()-32,step);
        password.SetImage(image);
        password.SetOpacity(1);
      }
      Plymouth.SetDisplayPasswordFunction(display_password_callback);
      fun display_normal_callback() {
        password.SetOpacity(0);
      }
      Plymouth.SetDisplayNormalFunction(display_normal_callback);
      SCRIPT
    '';
  };

  ourosAssetsPkg = pkgs.stdenvNoCC.mkDerivation {
    pname = "ouros-branding-assets";
    version = "1.0.0";
    dontUnpack = true;
    installPhase = ''
      mkdir -p "$out/share/icons/hicolor/256x256/apps" \
               "$out/share/icons/hicolor/128x128/apps" \
               "$out/share/pixmaps" \
               "$out/share/ouros"
      cp ${emblem256} "$out/share/icons/hicolor/256x256/apps/ouros.png"
      cp ${emblem128} "$out/share/icons/hicolor/128x128/apps/ouros.png"
      cp ${emblem256} "$out/share/pixmaps/ouros.png"
      cp -r ${../../../assets/branding/ouros/spinner} "$out/share/ouros/spinner"
      cp ${bannerTxt} "$out/share/ouros/banner.txt"
      cp ${sprite56} "$out/share/ouros/sprite-56.rgb"
    '';
  };
in {
  options.mySystem.branding = {
    enable = lib.mkOption {
      type = lib.types.bool;
      default = true;
      description = "Enable Ouros OS branding (Ouroboros Plymouth boot splash, OS identity, icons, and TUI banner).";
    };

    plymouth = lib.mkOption {
      type = lib.types.bool;
      default = false;
      description = "Enable Plymouth with the Ouros theme and verbose boot output.";
    };
  };

  config = lib.mkIf cfg.enable {
    system.nixos.distroName = lib.mkDefault "Ouros";

    environment.etc."ouros/banner.txt".source = bannerTxt;
    environment.etc."ouros/emblem.png".source = emblem256;
    environment.etc."ouros/sprite-56.rgb".source = sprite56;

    environment.systemPackages = [
      ourosAssetsPkg
      pkgs.adwaita-icon-theme
    ];


    boot = {
      plymouth = lib.mkIf cfg.plymouth {
        enable = lib.mkDefault true;
        theme = lib.mkDefault "ouros";
        themePackages = [ourosPlymouthTheme];
        logo = lib.mkDefault emblem128;
      };
      consoleLogLevel = lib.mkDefault 5;
      kernelParams =
        [
          "udev.log_level=3"
          "systemd.show_status=true"
          "rd.systemd.show_status=true"
        ]
        ++ lib.optionals cfg.plymouth [
          "plymouth.use-simpledrm"
        ];
    };
  };
}
