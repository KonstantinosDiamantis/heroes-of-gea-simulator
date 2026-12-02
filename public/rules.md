# Δοκιμαστικό αντίγραφο v07 — +2 Force από τον R2

# Heroes of Gea - Rulebook v0.4 (Land playtest)

Status: Δοκιμαστική έκδοση. Μοναδική λειτουργική αλλαγή: ο κανόνας Land για την ανάπτυξη κάρτας.
Βάση: Final Rulebook v0.3 (2026-07-02)
Γλώσσα: Ελληνικά με standard English gameplay terms

## Design Locks

Αυτές είναι οι αποφάσεις του v0.3 μαζί με τον δοκιμαστικό κανόνα Land του v0.4:

- Το παιχνίδι είναι TCG / board-game εμπνευσμένο από Clash Royale logic, αλλά παίζεται με κάρτες, lanes, Front/Back θέσεις και καθαρά timing windows.
- Το παλιό τέταρτο upgrade slot έχει αφαιρεθεί πλήρως από το παιχνίδι.
- Κάθε playable card έχει: 1 Ability, 1 Synergy, 1 Interaction.
- Το deck έχει 10 unique cards.
- Το starting hand έχει 5 cards.
- Κάθε παίκτης ξεκινάει με 8 Force.
- Το μέγιστο Force είναι 10.
- Το Force ξοδεύεται για να παιχτούν κάρτες.
- Τα Lands είναι identity / requirement system. Δεν αφαιρούνται όταν χρησιμοποιούνται, εκτός αν card text λέει ρητά Spend, Sacrifice ή Remove Land.
- Για να παίξεις κάρτα, πλήρωσε το Force της και έχε τουλάχιστον ένα από τα Lands στο πεδίο Land. Η κάθετος (/) σημαίνει «ή». Τα Cost των ικανοτήτων ελέγχονται χωριστά.
- Τα βασικά Lands είναι Tech, Order, Magic.
- Κάθε παίκτης διαλέγει 1 Faction Tower / King Tower Loadout πριν το παιχνίδι.
- Κάθε Faction Tower δίνει +1 starting Land της φατρίας.
- Τα Towers έχουν κοινά stats για όλες τις φατρίες: Side Tower Attack 1 / Health 8, King Tower Attack 1 / Health 15.
- 8 Faction Towers δίνουν +1 Attack σε στενό champion/type group.
- 8 Faction Towers δίνουν +1 Health σε στενό champion/type group.
- Ο ενεργός παίκτης δηλώνει την επίθεση του, ο αμυνόμενος απαντάει, μετά λύνεται η μάχη.
- Ο αμυνόμενος μπορεί να παίξει όσες απαντήσεις αντέχει το Force και τα Land requirements του.
- Τα Spells και τα ειδικά effects μπορούν να παιχτούν πριν λυθεί η μάχη, αν το timing τους το επιτρέπει.
- Αν μία αμυντική κάρτα επιζήσει, μένει στο board και είναι έτοιμη για την επόμενη επίθεση του παίκτη της.
- Όταν μία κάρτα που επιτίθεται φτάσει σε Tower, κάνει το Core Damage της και μετά βγαίνει από το board, εκτός αν το card text λέει αλλιώς.
- Τα surviving units ανανεώνουν τα Health stats τους στην αρχή της επόμενης επίθεσης του controller τους, εκτός αν spell, ability ή status λέει αλλιώς.
- Οι CR-inspired κάρτες που στο Clash Royale δεν κάνουν damage σε units έχουν Attack 0 στο Heroes of Gea. Μπορούν όμως να έχουν Core Damage ή Ability damage αν το card text το γράφει.

## Card Template

Κάθε τελική κάρτα πρέπει να γράφεται με απλό, ουσιαστικό text:

```text
Card Name
Αντιστοιχία / Inspiration
Faction
Force
Land
Type
Role
Stats: Attack X / Health X / Core Damage X

Ability: κύριο effect της κάρτας.
Synergy: πώς δυναμώνει με συγκεκριμένο ally, faction, role, land ή board state.
Interaction: ουσιαστικό timing/counterplay/targeting rule.
```

Το card text υπερισχύει του rulebook όταν υπάρχει καθαρή σύγκρουση.

Παράδειγμα:

```text
Knight
Force: 3
Land: Order
Type: Ground Melee Unit
Role: Mini Tank / Frontline
Stats: Attack 2 / Health 4 / Core Damage 1

Ability: Hold the Line: Αν μπει στο Front, παίρνει +1 Health μέχρι να τελειώσει η μάχη.
Synergy: Order Formation: Αν έχεις άλλο Order ally στο ίδιο lane, παίρνει +1 Attack στο πρώτο hit.
Interaction: Front Duel: Σταματάει Ground attackers στο Front, αλλά δεν μπορεί να σταματήσει Speed ή Flying direct pressure εκτός αν το text του το λέει.
```

## RULEBOOK - ΜΕΡΟΣ Α: Βασικοί Κανόνες Παιχνιδιού

## Σκοπός Του Παιχνιδιού

Σκοπός κάθε παίκτη είναι να καταστρέψει το King Tower του αντιπάλου.

Κερδίζεις αμέσως όταν το enemy King Tower φτάσει 0 Health.

Τα Side Towers μπορούν να καταστραφούν, αλλά δεν δίνουν νίκη από μόνα τους. Όταν καταστραφεί ένα Side Tower, το αντίστοιχο lane ανοίγει και το Core Damage που θα πήγαινε σε αυτό το Side Tower πηγαίνει πλέον στο King Tower.

## Το Ταμπλό

Το board χωρίζεται σε 3 lanes:

- Left Lane
- Center Lane
- Right Lane

Κάθε lane έχει 2 βασικές θέσεις:

- Front
- Back

Οι βασικές θέσεις του board είναι:

- Front Left
- Back Left
- Front Center
- Back Center
- Front Right
- Back Right

Το Front είναι η βασική γραμμή μάχης. Εκεί σταματάνε οι περισσότερες επιθέσεις.

Το Back είναι η θέση υποστήριξης. Τα ranged Back units μπορούν να χτυπάνε, ενώ τα melee Back units συνήθως περιμένουν μέχρι να ανοίξει το Front.

Το Center μπορεί να επηρεάζει left και right ανάλογα με το card text. Αν ένα Center unit πρέπει να μετακινηθεί σε side lane, ο controller του επιλέγει Left ή Right, εκτός αν effect ορίζει αλλιώς.

## Towers

Κάθε παίκτης έχει:

```text
Left Side Tower
Attack: 1
Health: 8

Right Side Tower
Attack: 1
Health: 8

King Tower
Attack: 1
Health: 15
```

Τα Tower stats είναι ίδια σε όλες τις φατρίες. Η φατρία δεν αλλάζει την άμυνα/επίθεση των Towers, αλλά δίνει μικρό deckbuilding bonus.

### Tower Damage

Τα Towers δέχονται damage κυρίως από Core Damage ή από card text που γράφει ότι χτυπάει Tower.

Όταν ένα unit χτυπάει Tower, δεν χρησιμοποιεί το Attack του. Χρησιμοποιεί μόνο το Core Damage του.

Παράδειγμα:

- Ένα unit έχει Attack 4 / Health 3 / Core Damage 1.
- Αν χτυπήσει enemy unit, χρησιμοποιεί Attack 4.
- Αν φτάσει σε Side Tower ή King Tower, κάνει μόνο Core Damage 1.

### Tower Attack

Το Attack 1 των Towers χρησιμοποιείται όταν το Tower συμμετέχει σε Tower Defense Step ή όταν card text ενεργοποιεί Tower hit.

Default:

- Side Tower μπορεί να κάνει 1 damage σε valid attacker που έφτασε στο δικό του lane.
- King Tower κάνει 1 damage μόνο όταν είναι valid target/active από lane opening ή card text.
- Tower Attack δεν είναι συνεχές passive machine gun. Γίνεται μόνο στο σχετικό combat/tower window.

### Side Tower Down

Αν πέσει το Left Side Tower, κάθε επόμενο valid Core Damage από Left Lane πηγαίνει στο King Tower.

Αν πέσει το Right Side Tower, κάθε επόμενο valid Core Damage από Right Lane πηγαίνει στο King Tower.

Το Center Lane μπορεί να στοχεύσει Side Tower ή King Tower μόνο όπως ορίζει το board state ή card text.

## Faction Tower / King Tower Loadouts

Πριν το παιχνίδι, κάθε παίκτης διαλέγει 1 Faction Tower / King Tower Loadout.

Το Faction Tower:

- Δεν μπαίνει στο deck.
- Δεν μετράει στις 10 cards.
- Δίνει +1 starting Land.
- Δίνει ένα απλό +1 Attack ή +1 Health bonus σε συγκεκριμένο στενό champion/type group.

### Attack Loadouts

| Faction | Starting Land | Faction Ability |
|---|---|---|
| Doryn | +1 Order | Όλα τα rapid-fire damage champions παίρνουν +1 Attack. |
| Drakonia | +1 Order | Όλα τα Duelist/Dragonblade damage champions παίρνουν +1 Attack. |
| Elvenon | +1 Magic | Όλα τα Marksman/Astral damage champions παίρνουν +1 Attack. |
| Gobmire | +1 Tech | Όλα τα Scrap/Bait damage champions παίρνουν +1 Attack. |
| HagZur | +1 Order | Όλα τα Warband/Bruiser damage champions παίρνουν +1 Attack. |
| Necroth | +1 Magic | Όλα τα Undead/Soul damage champions παίρνουν +1 Attack. |
| Noctyra | +1 Magic | Όλα τα Hidden/Ambush damage champions παίρνουν +1 Attack. |
| Vaelora | +1 Magic | Όλα τα Tide/Flying damage champions παίρνουν +1 Attack. |

### Health Loadouts

| Faction | Starting Land | Faction Ability |
|---|---|---|
| Aegeon | +1 Order | Όλα τα Formation/Center champions παίρνουν +1 Health. |
| Althyr | +1 Magic | Όλα τα Beast/Root champions παίρνουν +1 Health. |
| Culzaoun | +1 Tech | Όλα τα Machine/Structure champions παίρνουν +1 Health. |
| Evgar | +1 Order | Όλα τα Guardian/Protector champions παίρνουν +1 Health. |
| Frostulf | +1 Magic | Όλα τα Frost/Berserker champions παίρνουν +1 Health. |
| Solar | +1 Order | Όλα τα Sun/Protector champions παίρνουν +1 Health. |
| Stonebarrow | +1 Tech | Όλα τα Siege/Structure champions παίρνουν +1 Health. |
| Trollenheim | +1 Magic | Όλα τα Troll/Root Tank champions παίρνουν +1 Health. |

### Tower Bonus Eligibility

Το +1 Attack ή +1 Health εφαρμόζεται μόνο σε matching eligible champion cards.

Δεν εφαρμόζεται σε:

- Spells
- Faction Tower cards
- Κάρτες με Attack 0 όταν το bonus είναι +1 Attack
- Generated tokens, εκτός αν το card text λέει ότι παίρνουν το faction bonus

## Deck Και Χέρι

Κάθε παίκτης παίζει με:

- 10 unique cards στο deck
- 5 cards στο starting hand
- 1 Faction Tower / King Tower Loadout εκτός deck
- Lands εκτός deck

Δεν επιτρέπονται δύο ίδια cards στο ίδιο deck.

Generated units, tokens και summoned cards δεν μετράνε ως copies μέσα στο deck.

### Setup

1. Κάθε παίκτης διαλέγει Faction Tower / King Tower Loadout.
2. Κάθε παίκτης φτιάχνει deck 10 unique cards.
3. Κάθε παίκτης ανακατεύει το deck.
4. Κάθε παίκτης τραβάει 5 cards.
5. Κάθε παίκτης ξεκινάει με 8 Force.
6. Κάθε παίκτης παίρνει το +1 starting Land από το Faction Tower του.
7. Ορίζεται ποιος παίζει πρώτος.

### Draw Rule

Κάθε φορά που ένας παίκτης παίζει card από το hand του, τραβάει αμέσως 1 card.

Αυτό σημαίνει ότι το χέρι κρατάει flow όπως στο Clash Royale cycle, αλλά με TCG deck.

Παράδειγμα:

- Έχεις 5 cards στο hand.
- Παίζεις 1 card.
- Πληρώνεις Force.
- Η card μπαίνει στο board ή λύνει το spell effect.
- Τραβάς αμέσως 1 card.

Αν τελειώσει το draw pile, ανακατεύεις το discard και φτιάχνεις νέο draw pile.

Αν δεν υπάρχει draw pile και discard, δεν χάνεις. Συνεχίζεις με ό,τι έχεις στο hand και στο board.

## Πόροι

Το παιχνίδι χρησιμοποιεί 2 βασικά resource systems:

- Force
- Lands

### Force

Το Force είναι ο spendable πόρος.

Κανόνες:

- Κάθε παίκτης ξεκινάει με 8 Force.
- Maximum Force: 10.
- Το Force ξοδεύεται όταν παίζεις cards.
- Unspent Force μένει στον παίκτη, μέχρι το maximum 10.
- Από τον δεύτερο γύρο και μετά, στην αρχή κάθε round, και οι δύο παίκτες παίρνουν +2 Force μέχρι το maximum 10.

Παράδειγμα:

- Ξεκινάς με 8 Force.
- Παίζεις card Force 4.
- Μένεις με 4 Force.
- Ο αντίπαλος δεν παίζει τίποτα και μένει με 8 Force.
- Στον επόμενο γύρο, εσύ έχεις λιγότερο Force γιατί επένδυσες σε board, ενώ ο αντίπαλος κράτησε απάντηση.

### Lands

Τα Lands είναι identity / requirement σύστημα.

Τα βασικά Lands είναι:

- Tech
- Order
- Magic

Κάθε Faction Tower δίνει +1 starting Land.

Από τον δεύτερο γύρο και μετά, κάθε παίκτης διαλέγει +1 Land στην αρχή του round, μέχρι το maximum 5 Lands.

Maximum Lands: 5 total.

Όταν ένας παίκτης έχει ήδη 5 Lands, μπορεί σε κάθε Resource Phase να αντικαταστήσει 1 Land με άλλο Land της επιλογής του.

### Land Requirements

**Ανάπτυξη κάρτας:** Πλήρωσε το αναγραφόμενο Force και έχε τουλάχιστον 1 Land ενός από τους τύπους που εμφανίζονται στο πεδίο `Land`. Το `Order / Magic` σημαίνει 1 Order **ή** 1 Magic (και επιτρέπεται να έχεις και τα δύο). Αν μια συγκεκριμένη κάρτα απαιτεί ρητά περισσότερα Lands για την ανάπτυξη, εφαρμόζεται το κείμενό της. Το τεστ Land δεν παρακάμπτει timing, στόχους ή άλλους περιορισμούς.

**Ability και Synergy:** Κάθε effect ελέγχει ανεξάρτητα το δικό του `Cost` στο δικό του timing. Το `Cost: 1 Order + 1 Magic` χρειάζεται και τα δύο. Το `Cost: 2 Magic` χρειάζεται δύο Magic. Το `Δωρεάν` δεν ζητά Land, αλλά δεν παρακάμπτει τις υπόλοιπες προϋποθέσεις. Αν δεν καλύπτεται το Cost, δεν ενεργοποιείται το effect. Η απόκτηση του κατάλληλου Land αργότερα δεν επαναλαμβάνει trigger που έχει ήδη περάσει.

**Παράδειγμα ανάπτυξης:** Με 4 Force και μόνο 1 Magic παίζεις Sea Bastion (`Land: Order / Magic`). Δεν ενεργοποιείς όμως το Tidewall Guard πριν έχεις 1 Order και συμβεί το γεγονός που ορίζει η κάρτα. Το ότι παίζεται η κάρτα δεν σημαίνει ότι πληρούνται όλα τα effects της.

Default: Δεν αφαιρείς Lands όταν πληρώνεις τέτοιο cost.

Αφαιρείς Land μόνο αν το card text γράφει καθαρά:

- Spend 1 Land
- Sacrifice 1 Land
- Remove 1 Land

Παράδειγμα:

- Έχεις 2 Order και 1 Tech.
- Παίζεις Ability με Cost: 1 Order.
- Το effect είναι valid επειδή έχεις τουλάχιστον 1 Order.
- Μετά το effect συνεχίζεις να έχεις 2 Order και 1 Tech.

## Σειρά Γύρου

Κάθε round έχει ενεργό παίκτη.

Ο ενεργός παίκτης είναι αυτός που δηλώνει την κύρια επίθεση του round. Ο άλλος παίκτης είναι ο αμυνόμενος.

Το initiative εναλλάσσεται κάθε round, εκτός αν card effect λέει ότι κλέβει, αλλάζει ή κρατάει τη σειρά.

### Round Structure

1. Start Phase
2. Resource Phase
3. Active Play / Attack Declaration Phase
4. Defender Response Phase
5. Spell / Reaction Window
6. Combat Phase
7. Tower Damage Phase
8. Death / Trigger Phase
9. Refresh / End Phase

### 1. Start Phase

Ελέγχονται start-of-round effects.

Αν είναι Round 1, οι παίκτες έχουν ήδη:

- 8 Force
- 5 cards στο hand
- +1 starting Land από Faction Tower

### 2. Resource Phase

Από Round 2 και μετά:

- Και οι δύο παίκτες παίρνουν +2 Force, μέχρι max 10.
- Και οι δύο παίκτες παίρνουν +1 Land της επιλογής τους, μέχρι max 5.
- Αν ένας παίκτης έχει ήδη 5 Lands, μπορεί να αντικαταστήσει 1 Land.

### 3. Active Play / Attack Declaration Phase

Ο ενεργός παίκτης παίζει όσες cards θέλει και αντέχει το Force του.

Ο ενεργός παίκτης δηλώνει ολόκληρη την επίθεση του:

- Ποιες cards παίζει.
- Σε ποιο lane μπαίνουν.
- Αν μπαίνουν Front ή Back.
- Ποια effects ενεργοποιεί.
- Ποια cards είναι μέρος της active attack.

Οι cards παίζονται φανερά.

Δεν υπάρχει όριο στον αριθμό cards που μπορεί να παίξει ο ενεργός παίκτης, αρκεί να πληρώνει Force και να καλύπτει Land requirements.

Παράδειγμα:

- Παίζεις Knight στο Front Left.
- Παίζεις Archer στο Back Left.
- Παίζεις Spell πριν τη μάχη.
- Δηλώνεις ότι το Left Lane είναι η κύρια επίθεση.
- Ο αντίπαλος τώρα έχει δικαίωμα να απαντήσει πριν το Knight κάνει Core Damage.

### 4. Defender Response Phase

Ο αμυνόμενος μπορεί να παίξει cards ως απάντηση.

Μπορεί να παίξει:

- Units
- Structures
- Spells
- Effects που γράφουν Response, Reaction, Counter ή παρόμοιο timing

Ο αμυνόμενος μπορεί να παίξει όσες cards αντέχει το Force του και τα Land requirements του.

Οι αμυντικές cards μπαίνουν στο board πριν λυθεί η μάχη.

Default:

- Οι αμυντικές units σταματούν/μπλοκάρουν/πολεμούν στην τρέχουσα μάχη.
- Αν επιζήσουν, μένουν στο board.
- Δεν κάνουν δικό τους Core Damage στον ίδιο γύρο, επειδή η active attack ανήκει στον ενεργό παίκτη.
- Στον επόμενο γύρο, όταν ο controller τους γίνει ενεργός παίκτης, μπορούν να ξεκινήσουν την επίθεση έτοιμες.

Εξαίρεση:

- Speed Units
- Suicide Units
- Ambush / Counterattack cards
- Card text που λέει ότι η αμυντική card επιτίθεται άμεσα

Παράδειγμα:

- Εσύ παίζεις Knight ως ενεργός παίκτης.
- Ο αντίπαλος παίζει Guard ως defender response.
- Γίνεται fight.
- Αν ο Guard επιζήσει, μένει στο lane.
- Στον επόμενο γύρο ο αντίπαλος ξεκινάει την επίθεση του έχοντας ήδη Guard στο board.

### 5. Spell / Reaction Window

Πριν λυθεί η μάχη, ανοίγει window για spells και reactions.

Σε αυτό το window μπορούν να παιχτούν:

- Fast Spells
- Counter Spells
- Interrupts
- Effects που γράφουν Before Combat
- Effects που γράφουν When opponent plays
- Effects που κλέβουν ή αλλάζουν initiative

Default order:

- Τα δηλωμένα non-counter effects λύνονται με τη σειρά που παίχτηκαν.
- Τα Counter / Interrupt effects λύνονται αμέσως πάνω στο valid target τους.
- Αν ένα effect αλλάζει τη σειρά, ακολουθείται το card text.

Παράδειγμα:

- Ο ενεργός παίκτης παίζει heavy unit.
- Ο αμυνόμενος έχει effect: "When opponent plays a heavy unit, steal the attack turn."
- Το effect παίζεται στο Reaction Window.
- Αν είναι valid, αλλάζει το initiative πριν τη μάχη.

### 6. Combat Phase

Η μάχη λύνεται ανά lane.

Default Lane Order:

1. Left Lane
2. Center Lane
3. Right Lane

Αν active attack δηλώνει συγκεκριμένο lane priority, ακολουθείται αυτό, εκτός αν card text λέει αλλιώς.

Μέσα σε κάθε lane, λύνονται πρώτα τα Front combats και μετά τα Back support attacks.

### 7. Tower Damage Phase

Αν μία attacking card δεν έχει valid enemy unit να τη σταματάει και έχει ανοιχτό path προς Tower:

- Κάνει το γραμμένο Core Damage της.
- Το damage πηγαίνει στο Side Tower του lane.
- Αν το Side Tower έχει πέσει, πηγαίνει στο King Tower.
- Μετά η attacking card βγαίνει από το board, εκτός αν card text λέει ότι μένει.

### 8. Death / Trigger Phase

Λύνονται:

- On Death effects
- Summon effects
- Death damage
- Poison ticks, αν γράφονται για αυτό το timing
- Cleanup effects
- Effects που ενεργοποιούνται όταν πέσει Tower

### 9. Refresh / End Phase

Στο τέλος του round:

- Αφαιρούνται προσωρινά buffs/debuffs που γράφουν until end of round.
- Οι attacking cards που έκαναν Core Damage έχουν ήδη φύγει από το board.
- Οι defending survivors μένουν στο board.
- Τα surviving board units ανανεώνουν Health στην αρχή της επόμενης επίθεσης του controller τους, εκτός αν effect γράφει Wound, Burn, Poison, Frozen, Marked ή άλλο persistent status.
- Τα Back units που δεν είχαν valid target μπορούν να προωθηθούν Front για τον επόμενο γύρο, αν ισχύει ο Back Advance Rule.

## Τοποθέτηση Καρτών

Οι κάρτες παίζονται φανερά.

Μία θέση του board μπορεί να έχει πάνω από μία card, εκτός αν effect λέει ότι μια θέση είναι full, blocked ή locked.

Δεν υπάρχει θεωρητικό όριο χωρητικότητας ανά θέση στο v0.3.

Μπορείς να παίξεις card σε άλλο lane από αυτό που δέχεται επίθεση, αν το card text και το timing το επιτρέπουν.

Παράδειγμα:

- Ο αντίπαλος επιτίθεται Left.
- Εσύ μπορείς να απαντήσεις Left για να μπλοκάρεις.
- Μπορείς όμως να παίξεις και Speed Unit Right, αν το timing της card σου επιτρέπει άμεση counter pressure.

## Targeting

Default rule:

Κάθε card χτυπάει το πρώτο valid target, εκτός αν card text λέει αλλιώς.

### Front Priority

Τα Front units στοχεύουν πρώτα enemy Front.

Αν δεν υπάρχει enemy Front, στοχεύουν enemy Back.

Αν δεν υπάρχει enemy unit και υπάρχει ανοιχτός δρόμος, κάνουν Core Damage.

### Back Ranged Priority

Τα ranged Back units μπορούν να χτυπήσουν:

1. Enemy Front
2. Enemy Back
3. Speed/Flying/Backline target, αν είναι valid

Αν δεν υπάρχει valid enemy target, δεν κάνουν Core Damage στον ίδιο γύρο. Μπορούν να προωθηθούν Front για τον επόμενο γύρο.

### Back Melee Priority

Τα melee Back units συνήθως δεν επιτίθενται όσο υπάρχει Front combat.

Μπορούν να επιτεθούν αν:

- Το Front έχει ανοίξει.
- Το card text τους λέει ότι μπορούν.
- Έχουν Ambush, Reach, Leap, Pull ή άλλο ειδικό rule.

### Flying / Ground

- Ground Melee δεν χτυπά Flying, εκτός αν card text λέει αλλιώς.
- Ground Ranged χτυπά Flying.
- Flying Melee χτυπά Ground και Flying.
- Flying Ranged χτυπά Ground και Flying.
- Spells χτυπάνε ό,τι γράφουν.

## Βασικός Κανόνας Μάχης

Όταν μία card κάνει attack σε άλλη card:

- Αν Attack >= target Health, το target πεθαίνει.
- Αν Attack < target Health, το target επιζεί για το τρέχον combat step.
- Αν δεχτεί και άλλο valid hit στο ίδιο combat, το νέο damage υπολογίζεται πάνω στο υπόλοιπο Health.

Default Damage Memory:

- Το damage πάνω σε units κρατάει μόνο μέσα στο τρέχον combat step.
- Αν η card επιζήσει και πάει στον επόμενο γύρο, το Health της ανανεώνεται.
- Persistent damage υπάρχει μόνο αν το card text γράφει Wound, Poison, Burn, Mark, Scar ή άλλο status.

Παράδειγμα:

- Knight Attack 2 χτυπά Guard Health 3.
- Ο Guard μένει με 1 Health για το τρέχον combat step.
- Αν Archer κάνει άλλο 1 damage στον Guard στο ίδιο combat, ο Guard πεθαίνει.
- Αν ο Guard επιζήσει μέχρι το επόμενο round χωρίς persistent status, επιστρέφει στο printed Health του.

## Core Damage Rule

Όταν μία card χτυπάει Tower ή King Tower:

- Χρησιμοποιεί Core Damage.
- Δεν χρησιμοποιεί Attack.
- Μετά βγαίνει από το board, εκτός αν card text λέει ότι μένει.

Μόνο cards που έχουν δικαίωμα να φτάσουν σε Tower κάνουν Core Damage.

Default:

- Το active Front attacker κάνει Core Damage αν καθαρίσει το lane.
- Το Back δεν κάνει Core Damage στον ίδιο γύρο.
- Το defender unit δεν κάνει Core Damage στον ίδιο γύρο, εκτός αν είναι Speed / Counterattack / card text exception.

Παράδειγμα:

- Παίζεις Knight με Core Damage 1.
- Ο αντίπαλος δεν παίζει blocker.
- Ο Knight χτυπάει Side Tower για 1 Core Damage.
- Μετά ο Knight βγαίνει από το board.

## Front Exit Rule

Κάθε active attacking Front unit που:

- Συμμετείχε σε combat
- Επέζησε
- Δεν έχει πια enemy unit μπροστά του
- Έχει valid Tower path

κάνει το Core Damage του και μετά βγαίνει από το board.

Αυτό ισχύει πάντα, εκτός αν card text λέει αλλιώς.

Παράδειγμα:

- Παίζεις Knight στο Front.
- Ο αντίπαλος παίζει Skeleton blocker.
- Ο Knight σκοτώνει το Skeleton και επιζεί.
- Επειδή δεν υπάρχει άλλο blocker, κάνει Core Damage 1 στο Tower και φεύγει.

## Defender Survivor Rule

Αν μία defending card επιζήσει από το fight:

- Μένει στο board.
- Δεν κάνει Core Damage στον ίδιο γύρο.
- Στην επόμενη επίθεση του controller της είναι έτοιμη.
- Ανανεώνει Health στην αρχή της επόμενης επίθεσης του controller της, εκτός αν effect λέει αλλιώς.

Παράδειγμα:

- Ο ενεργός παίκτης παίζει Knight.
- Ο αμυνόμενος παίζει Mini Tank.
- Το Mini Tank επιζεί.
- Το Mini Tank μένει στο board.
- Στον επόμενο γύρο ο αμυνόμενος, τώρα ως ενεργός παίκτης, μπορεί να χτίσει επίθεση πάνω στο Mini Tank.

## Back Advance Rule

Αν ένα Back unit μείνει χωρίς ally Front μπροστά του και δεν έχει valid target:

- Προωθείται Front για τον επόμενο γύρο.
- Δεν κάνει Core Damage στον ίδιο γύρο, εκτός αν card text λέει αλλιώς.

Παράδειγμα:

- Archer είναι Back.
- Το Front ally πεθαίνει.
- Δεν υπάρχει enemy unit.
- Ο Archer δεν χτυπάει Tower τώρα.
- Στον επόμενο γύρο μπαίνει Front και μπορεί να συμμετέχει στην επίθεση.

## Speed Units

Speed Unit είναι μόνο card που το γράφει στο card text ή αναγνωρίζεται ως Speed από το card system.

Το Speed δεν είναι γενικό bonus. Δεν το παίρνει μια card επειδή είναι γρήγορη στο lore.

Speed Units αντιπροσωπεύουν κάρτες τύπου Hog Rider, Miner, Wall Breakers και αντίστοιχες HoG fast pressure cards.

Default Speed Rules:

- Μπορούν να απειλήσουν άμεσα στο γύρο που παίζονται.
- Δεν σταματιούνται από normal Front units.
- Δεν στοχεύονται από Front units, εκτός αν Front unit γράφει Speed Counter.
- Μπορούν να στοχευτούν από Back units, Spells ή explicit Speed Counter effects.
- Αν δεν σταματηθούν στο Response / Reaction Window, κάνουν Core Damage ή το ειδικό effect τους.
- Μετά φεύγουν από το board, εκτός αν card text λέει αλλιώς.

Παράδειγμα:

- Παίζεις Hog-type Speed Unit.
- Ο αντίπαλος έχει Tank στο Front.
- Το Tank δεν μπορεί να το σταματήσει από μόνο του.
- Ο αντίπαλος μπορεί να παίξει Spell, Back ranged unit ή Speed Counter.
- Αν δεν το κάνει, το Speed Unit κάνει Core Damage.

## Suicide Units

Suicide Unit είναι card που μπαίνει για άμεσο damage/effect και μετά φεύγει.

Default Suicide Rules:

- Δεν σταματιέται από normal Front units.
- Δεν μπαίνει σε κανονικό unit combat.
- Σταματιέται μόνο από Spell ή card ability που γράφει ότι counterάρει Suicide Units.
- Αν δεν counterαριστεί πριν λυθεί, κάνει damage και ό,τι γράφει το Ability της.
- Μετά φεύγει από το board.

Παράδειγμα:

- Παίζεις Wall Breaker-type Suicide Unit.
- Ο αντίπαλος έχει Front defender.
- Το Front defender δεν το σταματάει.
- Ο αντίπαλος πρέπει να παίξει Spell ή explicit Suicide Counter.
- Αν δεν το κάνει, το Suicide Unit κάνει το γραμμένο Core Damage/effect και φεύγει.

## Structures

Structure είναι card που μπαίνει στο board και μένει ως αμυντικό, utility ή siege object.

Default Structure Rules:

- Structures έχουν Health.
- Structures μπορούν να μπλοκάρουν, να τραβάνε target, να κάνουν spawn, να κάνουν repair ή να δημιουργούν effects ανάλογα με το card text.
- Το πρώτο damage που δέχεται Structure στον γύρο που παίζεται μειώνεται κατά 1, εκτός αν card text λέει ότι δεν έχει deploy protection.
- Structures δεν κάνουν Core Damage, εκτός αν γράφουν Siege, Direct Tower Pressure ή άλλο explicit rule.

Repair:

- Mechanics cards μπορούν να επιδιορθώνουν Towers ή Structures μόνο αν το card text το γράφει.
- Support cards μπορούν να κάνουν Heal σε units, Structures ή Towers μόνο αν το target είναι valid στο text.

## Spells

Spell είναι card που συνήθως λύνει άμεσα effect και μετά πάει discard.

Τα Spells μπορούν να έχουν διαφορετικό timing:

- Play Phase Spell: παίζεται μόνο από ενεργό παίκτη στο Active Play Phase.
- Response Spell: παίζεται από αμυνόμενο στο Defender Response Phase.
- Fast Spell: παίζεται στο Spell / Reaction Window.
- Counter Spell: παίζεται πάνω σε valid action/effect.

Αν το spell δεν γράφει timing, χρησιμοποιείται στο Play Phase του controller του.

Τα Spells μπορούν να κάνουν:

- Damage
- Heal
- Stun
- Freeze
- Pull
- Root
- Poison
- Summon
- Shield
- Counter
- Tower interaction

Ανάλογα με το spell, μπορεί να λυθεί πριν, κατά τη διάρκεια ή μετά τη μάχη.

## Ability / Synergy / Interaction

### Ability

Ability είναι το βασικό ειδικό effect της card.

Πρέπει να είναι απλό, ξεκάθαρο και usable.

Παράδειγμα:

```text
Ability: Shield Bash: Όταν μπει στο Front, κάνει 1 damage σε ένα enemy Front unit.
```

### Synergy

Synergy είναι effect που δυναμώνει όταν η card παίζεται με σωστό ally, faction, role, Land ή board state.

Παράδειγμα:

```text
Synergy: Order Formation *(Cost: 1 Order)*: Αν έχεις άλλο Order ally στο ίδιο lane, αυτή η card παίρνει +1 Health.
```

### Interaction

Interaction είναι ουσιαστικό counterplay ή timing rule.

Δεν πρέπει να είναι απλό flavor. Πρέπει να λέει πώς η card παίζει απέναντι σε κάτι.

Παράδειγμα:

```text
Interaction: Anti-Speed Brace: Μπορεί να στοχεύσει Speed Unit στο Response Window, αλλά μόνο αν βρίσκεται στο Back.
```

## RULEBOOK - ΜΕΡΟΣ Β: Keywords, Damage Types, Triggers Και Ειδικοί Κανόνες

Οι παρακάτω όροι λειτουργούν σαν κοινό λεξικό. Όταν μία card γράφει έναν από αυτούς τους όρους, δεν χρειάζεται να εξηγεί ξανά ολόκληρο τον κανόνα. Αρκεί να γράφει το keyword, το timing και το μοναδικό αποτέλεσμα της card.

Σημαίνει = ο πρακτικός κανόνας στο gameplay.

Συμβολίζει = η στρατηγική ταυτότητα που δίνει ο όρος στο παιχνίδι.

## Damage Types

### Normal Damage

Βασικό damage από Attack σε valid target.

### Splash Damage

Χτυπάει περισσότερα από ένα valid targets στην ίδια περιοχή που γράφει η card.

Παράδειγμα:

- Splash στο Front χτυπά όλα τα enemy Front units στο lane.
- Splash στο lane χτυπά Front και Back, αν το text το επιτρέπει.

### Burst Damage

Χωρίζεται σε πολλά μικρά hits.

Παράδειγμα:

- Burst 3 μπορεί να είναι 3 hits από 1 damage.
- Shields ή reductions μπορούν να μετρήσουν ανά hit, αν το card text το λέει.

### Pierce Damage

Χτυπάει target και συνεχίζει σε επόμενο valid target πίσω του ή στην ίδια γραμμή.

### Poison Damage

Damage over time ή area status.

Λύνεται όταν το spell/card text γράφει: before combat, after combat, end phase ή next round.

### Zap Damage

Συνήθως μικρό damage με reset/stun utility.

Μπορεί να αφαιρεί Speed Bonus, reset charge, ή σταματάει channel effect αν το γράφει.

### Magic Damage

Damage από supernatural effect. Μπορεί να αγνοεί armor, shield ή normal combat rules μόνο αν το text το λέει.

### Electric Damage

Damage που συχνά κάνει chain, stun ή reset.

### True / Direct Damage

Damage που παρακάμπτει μέρος του normal combat. Χρειάζεται πάντα explicit card text.

## Keywords Και Ρόλοι

### Unit

Card που μπαίνει στο board και συμμετέχει σε combat.

### Champion

Σημαντικό unit με faction identity ή ιδιαίτερο role. Τα Faction Tower bonuses εφαρμόζονται σε eligible champion cards.

### Tank

Υψηλό Health unit που κρατάει Front.

### Mini Tank

Μεσαίο defensive/bruiser unit που μπορεί να σταματήσει πίεση χωρίς να είναι full win condition.

### Win Condition

Card που απειλεί σοβαρά Tower ή King Tower.

### Backline

Unit που θέλει να παίζεται στο Back και να υποστηρίζει το Front.

### Anti-Air

Card που μπορεί να χτυπήσει Flying targets.

### Swarm

Card που αντιπροσωπεύει πολλά μικρά bodies ή πολύ φτηνό board pressure. Το Core Damage είναι card-level total, όχι ανά body, εκτός αν το text λέει αλλιώς.

### Bait

Card που αναγκάζει τον αντίπαλο να ξοδέψει συγκεκριμένη απάντηση.

### Control

Card που αλλάζει targeting, tempo, position ή timing.

### Pull

Μετακινεί valid enemy unit σε συγκεκριμένη θέση.

### Root

Κρατάει target στη θέση του ή το εμποδίζει να κινηθεί/προωθηθεί.

### Stun

Σταματά προσωρινά attack, channel ή Speed timing όπως γράφει το card text.

### Freeze

Κλειδώνει target μέχρι το timing που γράφει το spell/card.

### Ambush

Επιτρέπει σε card να χτυπήσει από απρόβλεπτη θέση ή στο Response Window, αν το text το γράφει.

### Hidden

Card που δεν μπορεί να στοχευτεί κανονικά μέχρι να αποκαλυφθεί από attack, spell, detection ή δικό της trigger.

### Siege

Card που μπορεί να απειλήσει Tower με ειδικό τρόπο.

Default:

- Siege χρησιμοποιεί Core Damage όταν χτυπά Tower.
- Siege δεν αγνοεί units εκτός αν το text το λέει.

### Summon

Δημιουργεί unit/token.

Summoned units:

- Δεν είναι στο deck.
- Δεν μετράνε ως duplicate cards.
- Παίρνουν stats και rules από το summoning text.

## No Unit Attack Rule

Κάρτες που στο Clash Royale δεν κάνουν damage σε units κρατάνε αυτή τη λογική.

Στο Heroes of Gea έχουν Attack 0, εκτός αν η HoG έκδοση τους έχει ξεκάθαρο διαφορετικό design.

Αυτό σημαίνει:

- Δεν σκοτώνουν units με basic attack.
- Μπορούν να κάνουν Core Damage αν φτάσουν σε Tower.
- Μπορούν να έχουν Ability που κάνει indirect damage, summon, pull, stun ή death effect.
- Μπορούν να είναι ακόμα δυνατές win condition cards.

Παράδειγμα:

- Hog-type card έχει Attack 0 / Core Damage 1.
- Δεν σκοτώνει Front unit.
- Αν περάσει ως Speed pressure και δεν counterαριστεί, κάνει Core Damage.

## Timing Priority

Όταν πολλά πράγματα συμβαίνουν στο ίδιο timing:

1. Check αν υπάρχει Counter / Interrupt.
2. Λύνονται immediate prevention effects.
3. Λύνονται active player effects με τη σειρά που παίχτηκαν.
4. Λύνονται defender response effects με τη σειρά που παίχτηκαν.
5. Λύνονται combat hits.
6. Λύνονται death triggers.
7. Λύνονται tower triggers.

Αν δύο effects έχουν ίδιο timing και δεν υπάρχει ξεκάθαρη σειρά, ο ενεργός παίκτης αποφασίζει τη σειρά για τα δικά του effects και μετά ο αμυνόμενος για τα δικά του.

Αν effect λέει "before", "after", "instead", "when", "if", ακολουθείται το ακριβές wording.

## RULEBOOK - ΜΕΡΟΣ Γ: Παραδείγματα Και Playtest Reference

## Παραδείγματα Πλήρους Γύρου

### Παράδειγμα 1 - Απλή επίθεση με Knight

1. Ο Παίκτης Α είναι ενεργός.
2. Έχει 8 Force.
3. Παίζει Knight με Force 3 στο Front Left.
4. Τραβάει 1 card.
5. Δηλώνει Left Lane attack.
6. Ο Παίκτης Β δεν απαντάει.
7. Στο Combat Phase δεν υπάρχει enemy unit.
8. Στο Tower Damage Phase ο Knight κάνει Core Damage 1 στο Left Side Tower.
9. Ο Knight βγαίνει από το board.

### Παράδειγμα 2 - Defender survivor

1. Ο Παίκτης Α παίζει Knight στο Front Left.
2. Ο Παίκτης Β παίζει Guard στο Front Left ως απάντηση.
3. Ο Knight και ο Guard κάνουν fight.
4. Ο Guard επιζεί.
5. Ο Knight δεν φτάνει σε Tower.
6. Ο Guard μένει στο board.
7. Στον επόμενο γύρο ο Παίκτης Β μπορεί να ξεκινήσει επίθεση με τον Guard ήδη στο lane.

### Παράδειγμα 3 - Spell πριν τη μάχη

1. Ο Παίκτης Α παίζει Tank στο Front Center.
2. Ο Παίκτης Β παίζει defensive unit.
3. Πριν τη μάχη, ο Παίκτης Α παίζει Spell που κάνει Stun στο defensive unit.
4. Αν το Spell είναι valid, το defensive unit δεν χτυπάει στο πρώτο combat hit.
5. Η μάχη λύνεται με το νέο board state.

### Παράδειγμα 4 - Speed Unit

1. Ο Παίκτης Α παίζει Speed Unit στο Right Lane.
2. Ο Παίκτης Β έχει Front Tank στο Right Lane.
3. Το Front Tank δεν σταματάει το Speed Unit.
4. Ο Παίκτης Β παίζει Back ranged counter.
5. Αν το Back ranged counter σκοτώσει ή σταματήσει το Speed Unit, δεν γίνεται Core Damage.
6. Αν δεν το σταματήσει, το Speed Unit κάνει Core Damage και φεύγει.

### Παράδειγμα 5 - Suicide Unit

1. Ο Παίκτης Α παίζει Suicide Unit.
2. Ο Παίκτης Β δεν έχει Spell ούτε Suicide Counter.
3. Τα Front units του Παίκτη Β δεν το σταματάνε.
4. Το Suicide Unit κάνει το γραμμένο damage/effect.
5. Μετά βγαίνει από το board.

### Παράδειγμα 6 - Side Tower down

1. Το Left Side Tower του Παίκτη Β έχει 1 Health.
2. Ο Παίκτης Α κάνει Core Damage 1 από Left Lane.
3. Το Left Side Tower πέφτει.
4. Από εδώ και πέρα, valid Core Damage από Left Lane πηγαίνει στο King Tower.

## Card Legality Και Source Files

Το v0.3 card pool βασίζεται στα τελικά card outputs:

- 151 artwork/card text entries
- 16 Faction Tower / Loadout cards
- 135 playable troop/champion/structure artworks
- 16 Faction Spells

Τα Faction Towers δεν μετράνε στο deck.

Οι playable cards και τα Faction Spells μπορούν να χρησιμοποιηθούν στο deck, αν πληρούνται οι deckbuilding κανόνες.

## Playtest Reference

Το v0.3 balance pass δοκιμάστηκε με:

- 500.000 simulated matches
- 368 decks
- 151 parsed card entries
- Known CR-style 10-card deck adaptations
- Faction archetype generated decks
- Όλα τα 16 Tower/Faction Loadouts

Το playtest δεν αντικαθιστά real table testing. Χρησιμοποιείται για να εντοπίζει overperforming / underperforming cards, ακραία archetypes, tower bias και προβληματικά interactions.

## Golden Rules

1. Card text beats rulebook.
2. Core Damage χρησιμοποιείται μόνο σε Tower / King Tower hits.
3. Attack χρησιμοποιείται μόνο σε unit/structure combat, εκτός αν card text λέει αλλιώς.
4. Ο ενεργός παίκτης δηλώνει επίθεση πρώτος.
5. Ο αμυνόμενος απαντάει πριν γίνει damage στο Tower.
6. Speed και Suicide δεν σταματιούνται από normal Front units.
7. Defender survivors μένουν για την επόμενη επίθεση τους.
8. Active attackers που φτάνουν σε Tower κάνουν Core Damage και φεύγουν.
9. Για να παίξεις κάρτα, το / στο Land σημαίνει «ή». Τα Cost των effects ελέγχονται χωριστά. Δεν ξοδεύεις Land εκτός αν το text λέει Spend/Sacrifice/Remove.
10. Το παιχνίδι τελειώνει μόνο όταν πέσει το King Tower.


## Παράρτημα δοκιμής v07

Οι έξι κάρτες έχουν τα ρητά κείμενα στο `Cards V7 Playtest.md`. Οι όροι Shot, σώμα και split που ορίζονται εκεί είναι ειδικοί γι’ αυτές τις κάρτες και δεν αλλάζουν τα υπόλοιπα Swarm. Δύο ομάδες Moria Hogs είναι νόμιμοι ξεχωριστοί στόχοι, αλλά καμία δεν μπορεί να αναστηθεί ξεχωριστά. Η επίθεση που ξοδεύει αποθηκευμένο bonus είναι μία βασική επίθεση σε unit ή Structure, όχι επαφή με Tower. Guard/Building requirements και Land costs δεν παρακάμπτονται.
