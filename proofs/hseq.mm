$( Sequential composition for normal completion.
   ph = P, ps = R, ch = I, th = S, ta = Q. The middle state is x.
   Compose the two premises, regroup and eliminate the intermediate variable. $)
${
  $d ph x $.
  $d ta x $.
  hseq.first $e |- ( ( ph /\ ps ) -> ch ) $.
  hseq.second $e |- ( ( ch /\ th ) -> ta ) $.
  hseq $p |- ( ( ph /\ E. x ( ps /\ th ) ) -> ta ) $=
    wph wps wth wa vx wex wta
    wph wps wth wa wta vx
    wph wps wth wta
    wph wps wa wch wth wta hseq.first hseq.second sylan
    expl exlimdv imp
  $.
$}
