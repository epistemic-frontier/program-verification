$( Hoare-layer additions, depending on metamath-logic. $)
$c , Hoare $.
$v s t w $.
vs0 $f setvar s $.
vt0 $f setvar t $.
vw0 $f setvar w $.
whoare $a wff Hoare ( s , t , ph , ps , ch ) $.
df-hoare $a |- ( Hoare ( s , t , ph , ps , ch ) <-> A. s A. t ( ( ph /\ ps ) -> ch ) ) $.

${
  $d ph w $.  $d ta w $.
  hseq.first $e |- ( ( ph /\ ps ) -> ch ) $.
  hseq.second $e |- ( ( ch /\ th ) -> ta ) $.
  hseq $p |- ( ( ph /\ E. w ( ps /\ th ) ) -> ta ) $=
wph wps wth wa vw0 wex wta wph wps wth wa wta vw0 wph wps wth wta wph wps wa wch wth wta hseq.first hseq.second sylan expl exlimdv imp
  $.
$}

${
  hoare-conseq.1 $e |- A. s ( ph -> ps ) $.
  hoare-conseq.2 $e |- A. t ( th -> ta ) $.
  hoare-conseq.3 $e |- Hoare ( s , t , ps , ch , th ) $.
  hoare-conseq $p |- Hoare ( s , t , ph , ch , ta ) $=
wph wch wa wta wi vt0 wal vs0 wal wph wch wta vs0 vt0 whoare wph wch wa wta wi vt0 wal vs0 wph wch wa wta wi vt0 wph wch wa wth wta wph wps wch wth wph wps wi vs0 wal wph wps wi hoare-conseq.1 wph wps wi vs0 sp ax-mp wps wch wa wth wi vt0 wal wps wch wa wth wi wps wch wa wth wi vt0 wal vs0 wal wps wch wa wth wi vt0 wal wps wch wth vs0 vt0 whoare wps wch wa wth wi vt0 wal vs0 wal hoare-conseq.3 wps wch wth vs0 vt0 whoare wps wch wa wth wi vt0 wal vs0 wal wps wch wth vs0 vt0 df-hoare biimpi ax-mp wps wch wa wth wi vt0 wal vs0 sp ax-mp wps wch wa wth wi vt0 sp ax-mp sylan wth wta wi vt0 wal wth wta wi hoare-conseq.2 wth wta wi vt0 sp ax-mp syl ax-gen ax-gen wph wch wta vs0 vt0 whoare wph wch wa wta wi vt0 wal vs0 wal wph wch wta vs0 vt0 df-hoare biimpri ax-mp
  $.
$}

${
  $d w ph $.  $d w ta $.
  hoare-seq.1 $e |- Hoare ( s , w , ph , ps , ch ) $.
  hoare-seq.2 $e |- Hoare ( w , t , ch , th , ta ) $.
  hoare-seq $p |- Hoare ( s , t , ph , E. w ( ps /\ th ) , ta ) $=
wph wps wth wa vw0 wex wa wta wi vt0 wal vs0 wal wph wps wth wa vw0 wex wta vs0 vt0 whoare wph wps wth wa vw0 wex wa wta wi vt0 wal vs0 wph wps wth wa vw0 wex wa wta wi vt0 wph wps wch wth wta vw0 wph wps wa wch wi vw0 wal wph wps wa wch wi wph wps wa wch wi vw0 wal vs0 wal wph wps wa wch wi vw0 wal wph wps wch vs0 vw0 whoare wph wps wa wch wi vw0 wal vs0 wal hoare-seq.1 wph wps wch vs0 vw0 whoare wph wps wa wch wi vw0 wal vs0 wal wph wps wch vs0 vw0 df-hoare biimpi ax-mp wph wps wa wch wi vw0 wal vs0 sp ax-mp wph wps wa wch wi vw0 sp ax-mp wch wth wa wta wi vt0 wal wch wth wa wta wi wch wth wa wta wi vt0 wal vw0 wal wch wth wa wta wi vt0 wal wch wth wta vw0 vt0 whoare wch wth wa wta wi vt0 wal vw0 wal hoare-seq.2 wch wth wta vw0 vt0 whoare wch wth wa wta wi vt0 wal vw0 wal wch wth wta vw0 vt0 df-hoare biimpi ax-mp wch wth wa wta wi vt0 wal vw0 sp ax-mp wch wth wa wta wi vt0 sp ax-mp hseq ax-gen ax-gen wph wps wth wa vw0 wex wta vs0 vt0 whoare wph wps wth wa vw0 wex wa wta wi vt0 wal vs0 wal wph wps wth wa vw0 wex wta vs0 vt0 df-hoare biimpri ax-mp
  $.
$}
