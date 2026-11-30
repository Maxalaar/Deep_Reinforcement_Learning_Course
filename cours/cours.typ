// Cours : apprentissage par renforcement profond (sortie HTML)
// Compiler : typst compile --features html --format html cours/cours.typ cours/cours.html
// Une diapositive par fichier dans diapositives/ ; l'ordre et les parties sont fixés ici.
#import "theme.typ": *
#show: theme

#part.update(none)
#include "diapositives/01_titre.typ"
#include "diapositives/02_de_ca_a_ca.typ"
#include "diapositives/03_programme.typ"

#part.update[Qu'est-ce que l'apprentissage par renforcement ?]
#include "diapositives/04_trois_facons_d_apprendre.typ"
#include "diapositives/05_d_ou_ca_vient.typ"
#include "diapositives/06_ce_que_ca_sait_faire.typ"
#include "diapositives/07_antgrid.typ"
#include "diapositives/08_variations.typ"

#part.update[Le paradigme agent]
#include "diapositives/09_qu_est_ce_qu_un_agent.typ"
#include "diapositives/10_agent_et_algorithme.typ"

#part.update[Le processus de décision markovien]
#include "diapositives/11_le_cadre_etudie.typ"
#include "diapositives/12_processus_de_decision_markovien.typ"
#include "diapositives/13_ce_que_voit_la_fourmi.typ"

#part.update[La politique]
#include "diapositives/14_la_politique.typ"
#include "diapositives/15_trajectoire.typ"

#part.update[Les fonctions de valeur]
#include "diapositives/16_le_retour.typ"
#include "diapositives/17_valeur_d_un_etat.typ"
#include "diapositives/18_valeur_d_une_action.typ"
#include "diapositives/19_voir_la_valeur.typ"
#include "diapositives/20_la_politique_optimale.typ"

#part.update[Apprendre : critic-only]
#include "diapositives/21_la_boucle_d_apprentissage.typ"
#include "diapositives/22_la_politique_gloutonne.typ"
#include "diapositives/23_exploration.typ"
#include "diapositives/24_apprendre_avec_les_retours.typ"
#include "diapositives/25_la_politique_tabulaire.typ"
#include "diapositives/26_la_limite_du_tableau.typ"

#part.update[Le Deep Q-Network]
#include "diapositives/27_la_politique_profonde.typ"
#include "diapositives/28_architecture.typ"
#include "diapositives/29_apprendre_le_reseau.typ"
#include "diapositives/30_resultat.typ"
#include "diapositives/31_le_dqn.typ"
#include "diapositives/32_ameliorations_du_dqn.typ"

#part.update[À retenir]
#include "diapositives/33_a_retenir.typ"

#part.update(none)
#include "diapositives/34_questions.typ"
