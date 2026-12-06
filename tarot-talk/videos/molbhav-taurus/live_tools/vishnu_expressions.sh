cd /home/claude/ai/tarot-talk/cartoon-puppet
i=0
while IFS='|' read name json; do
  VIDEO=molbhav-taurus LAYER=vonly VFACE="$json" node render.js cuts/molbhav-taurus.js /tmp/fx/$name --stills=44.0 >/dev/null && echo $name
done <<'X'
0_now|{}
1_fedup|{"lid":0.55,"lidLow":0.1,"browL":0.35,"browR":0.35,"browSoft":0,"lookX":0,"lookY":0,"tiltF":-3,"mouthShape":"cat"}
2_smirk|{"lid":0.35,"lidLow":0.25,"browL":0.3,"browR":1.25,"browSoft":0,"lookX":22,"lookY":2,"tiltF":5,"mouthShape":"sly"}
3_shocked|{"lid":-0.1,"lidLow":0,"browL":1.5,"browR":1.5,"browSoft":0.4,"lookX":0,"lookY":0,"tiltF":0,"mouthShape":"o"}
4_sideeye|{"lid":0.5,"lidLow":0.3,"browL":0.45,"browR":0.8,"browSoft":0,"lookX":30,"lookY":4,"tiltF":-5,"mouthShape":"cat"}
5_laugh|{"eyeMode":"happy","mouthShape":"smileBig","browL":1.1,"browR":1.1,"tiltF":5}
6_stern|{"lid":0.25,"lidLow":0.15,"browL":0.1,"browR":0.1,"browSoft":-1.2,"lookX":0,"lookY":0,"tiltF":0,"mouthShape":"cat"}
X
