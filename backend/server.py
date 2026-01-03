from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import random

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class InnerState(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    number: int
    title: str
    frequency: str
    core: str
    experience: str
    oxymoron: str
    canon: str
    catharsis: str
    reality: str
    irony: str
    sarcasm: str
    essence: str
    story: str
    storySummary: str

class DivinationRequest(BaseModel):
    situation: str
    user_focus: Optional[str] = None

class DivinationResult(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_situation: str
    inner_state: InnerState
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# 64 Inner States - Czech version
INNER_STATES = [
    {
        "number": 1,
        "title": "Ego vs. Realita",
        "frequency": "Frekvence 'Asi Nejsem Božský'",
        "core": "🔮 Překvapení! Nejsi středem vesmíru. Ale to je vlastně osvobozující.",
        "experience": "🧘 Dnes udělej něco pro někoho jiného bez očekávání uznání.",
        "oxymoron": "⚡ Staň se menším, abys byl větším",
        "canon": "📜 Čím více se snažíš být důležitý, tím méně důležitý jsi",
        "catharsis": "🌟 Úleva z puštění potřeby být výjimečný",
        "reality": "💼 Šéf tě ignoruje, partner si všímá jen chyb, děti tě považují za bankomat",
        "irony": "😏 Snažíš se být hvězda, ale většina lidí ani neví, že existuješ",
        "sarcasm": "🙄 Jo jasně, celý svět jen čeká, až řekneš své mínění na Facebook",
        "essence": "Opravdová síla je v pokoře a sdílení prostoru s ostatními, ne v potřebě být středem pozornosti.",
        "story": "Kdy jsem přestal být středem vesmíru. Stojím v přeplněném metru. Někdo do mě strčí, ani se neomluví. Cítím vztek - jak si to dovoluje? Copak neví, kdo jsem? V práci mě šéf přeruší uprostřed prezentace. Doma děti křičí, když mluvím. Partner scrolluje telefonem, zatímco mu vyprávím o svém dni. Najednou to vidím - jsem jen jedna z miliard hvězd. Ne středem vesmíru, ale jeho součástí. A v tom poznání... úleva. Nemusím držet nebe, aby nespadlo. Mohu jen být. Dýchat. Existovat. Pustím potřebu být důležitý a něco zvláštního se stane - lidé se ke mně začnou přibližovat. Když nejsem nafouklý balon ega, je vedle mě místo pro ostatní. V tom prostoru mezi námi vzniká něco živého. Energie, která nás všechny propojuje. Už nemusím být hvězdou - stávám se součástí souhvězdí.",
        "storySummary": "Příběh ukazuje, jak obyčejnost a pokora otevírají cestu k hlubším vztahům a pocitu sounáležitosti, když člověk pustí tlak na vlastní výjimečnost."
    },
    {
        "number": 2,
        "title": "Ovládání vs. Odevzdání",
        "frequency": "Frekvence 'Musím Všechno Řídit'",
        "core": "🌊 Život je jako řeka, neboj se nechat se unášet.",
        "experience": "🛶 Dnes zkus nechat věci plynout, místo abys je řídil.",
        "oxymoron": "🔄 Odevzdání je nejvyšší formou kontroly",
        "canon": "📖 Kdo se snaží ovládnout vše, ztrácí vše podstatné",
        "catharsis": "🍃 Úleva z puštění potřeby mít vše pod kontrolou",
        "reality": "🔍 Čím více se snažíš ovládat, tím více ti věci unikají",
        "irony": "😂 Snažíš se být kapitánem, ale loď pluje sama, kam chce",
        "sarcasm": "🙃 Jasně, protože mít vše pod kontrolou je tak snadné... ne.",
        "essence": "Odevzdání a důvěra v proud života přináší klid a sílu zvládat nečekané.",
        "story": "Den, kdy jsem pustil kormidlo. Plánuji každou minutu. Kontrolní seznamy, časové osy, plány B, C až Z. Partner musí jíst v 18:00. Děti spát v 20:00. Projekt dokončen do pátku. Ale život se směje mým tabulkám. Auto nejede. Déšť kazí piknik. Dítě onemocní před důležitou schůzkou. Čím víc sevřu pěst, tím víc mi protéká mezi prsty. Jsem vyčerpaný bojem s větrnými mlýny. Pak to zkusím jinak. Nechám věci plynout. Auto nejede? Jdu pěšky a všimnu si rozkvetlé třešně. Déšť? Tančíme v kalužích. Nemocné dítě? Čteme si pohádky celý den. V tom puštění kontroly nacházím paradox - když přestanu řídit, věci se začnou dít samy. Správně. V pravý čas. Energie, kterou jsem marnil bojem, teď proudí volně. A v tom proudění je síla, která hory přenáší.",
        "storySummary": "Příběh ukazuje, jak puštění kontroly a důvěra v život přináší klid, sílu a schopnost najít radost i v nečekaném."
    },
    {
        "number": 3,
        "title": "Přijetí vs. Odpor",
        "frequency": "Frekvence 'To Není Spravedlivé'",
        "core": "🌈 Přijetí je klíčem k vnitřnímu klidu.",
        "experience": "🕊️ Dnes přijmi věci takové, jaké jsou, bez odporu.",
        "oxymoron": "✋ Odpor je přítelem změny",
        "canon": "📚 Co odporuje, to roste. Co přijmeš, to odchází.",
        "catharsis": "🌬️ Úleva z puštění boje proti realitě",
        "reality": "🪞 Světlo a stín jsou dvě strany téže mince, přijmi obě.",
        "irony": "😅 Bojuješ proti větru, ale vítr je tvůj nejlepší učitel.",
        "sarcasm": "🤦‍♂️ Jo, protože odporování realitě vždycky funguje skvěle.",
        "essence": "Přijetí je klíčem k vnitřnímu klidu a tvořivosti, odpor nás jen vyčerpává.",
        "story": "Tanec se stíny. 'To není fér!' křičí něco ve mně pokaždé, když život rozdává karty. Kolega dostane povýšení - já pracuji víc. Soused vyhraje v loterii - já šetřím celý život. Expartner má nový vztah - já jsem pořád sám. Bojuji s realitou jako s nepřítelem. Každé ráno vstávám do ringu. Každý večer usínám poražený. Odpor mě vysává, ale nemůžu přestat. Až jednoho dne... prostě sedím. Nechám bolest být bolestí. Nespravedlnost nespravedlností. Neměním, nebojuji, jen pozoruji. A stane se zázrak - to, čemu jsem odporoval, se začne měnit samo. Přijetí není rezignace. Je to objetí reality takové, jaká je. V tom objetí nacházím sílu, kterou jsem předtím marnil bojem. Energie odporu se mění v energii tvoření. A svět kolem najednou není nepřítel, ale učitel.",
        "storySummary": "Příběh ukazuje, jak přijetí reality místo boje proti ní přináší klid, sílu a schopnost pozitivně tvořit a měnit situaci."
    },
    {
        "number": 4,
        "title": "Strach vs. Odvaha",
        "frequency": "Frekvence 'Co Když Se Stane Nejhorší'",
        "core": "🦁 Odvaha není absence strachu, ale triumf nad ním.",
        "experience": "🏆 Dnes udělej něco, co tě děsí, ale zároveň vzrušuje.",
        "oxymoron": "🕶️ Strach je iluze, odvaha je realita",
        "canon": "📜 Kdo se nebojí, ten nežije. Kdo se nebojí riskovat, ten nezíská.",
        "catharsis": "🔥 Úleva z puštění strachu z neúspěchu",
        "reality": "⏳ Čas utíká, a s ním i příležitosti. Neboj se skočit.",
        "irony": "😱 Bojíš se tmy, ale tma je jen absence světla, ne nepřítel.",
        "sarcasm": "🙈 Jo, protože skrývání se před strachem vždycky vyřeší problémy.",
        "essence": "Odvaha znamená jednat i přes strach a tím rozšiřovat své možnosti.",
        "story": "Skok do neznáma. Stojím na kraji. Pode mnou tma. Srdce buší tak hlasitě, že neslyším vlastní myšlenky. 'Co když spadnu? Co když selžu? Co když...?' Strach mě paralyzuje. Dny, měsíce, roky stojím na stejném místě. Bezpečně. Nudně. Pomalu umíraje. Pak potkám starou ženu. 'Víš, čeho nejvíc lituji?' ptá se. 'Těch skoků, které jsem neudělala. Ne těch, při kterých jsem spadla.' Zavřu oči. Nadechnu se. A skočím. Padám? Ne - létám. Strach se mění v adrenalin, adrenalin v radost. Na druhé straně propasti objevuji sám sebe. Odvaha není absence strachu. Je to tanec s ním. V tom tanci nacházím energii, která mě žene vpřed. Každý překonaný strach je most k lepší verzi sebe. A když se spojíme - my, tanečníci se strachem - vytváříme svět, kde je bezpečné být odvážný.",
        "storySummary": "Příběh ukazuje, že každý překonaný strach je mostem k větší svobodě a novým možnostem."
    },
    {
        "number": 5,
        "title": "Izolace vs. Spojení",
        "frequency": "Frekvence 'Nikdo Mě Nepochopí'",
        "core": "🌐 Jsme všichni propojeni, i když to tak někdy nevypadá.",
        "experience": "🤝 Dnes se spoj s někým, koho neznáš, a sdílej s ním svůj příběh.",
        "oxymoron": "🔗 Izolace ve spojení, spojení v izolaci",
        "canon": "📖 Každý je na své cestě, ale nikdo není sám.",
        "catharsis": "🌊 Úleva z puštění pocitu osamělosti",
        "reality": "🏙️ Ve městě plném lidí se můžeš cítit osaměle, ale nejsi sám.",
        "irony": "😅 Hledáš spojení, ale stavíš si kolem sebe zdi.",
        "sarcasm": "🙄 Jo, protože být sám je vždycky lepší než být s někým, kdo tě chápe.",
        "essence": "Když si uvědomíme, že nejsme ostrovy, ale vlny ve stejném oceánu, osamělost se mění v sounáležitost.",
        "story": "Tanec se stíny. Osamělý v davu Metro plné lidí. Kavárna plná hlasů. Kancelář plná kolegů. A já? Jsem ostrov. Nikdo nevidí pod mou masku. Nikdo nechápe mé bitvy. Nikdo... Buduju zdi. Cihlu po cihle. \"Jsem jiný. Jsem složitý. Nikdo by to nepochopil.\" Ale za těmi zdmi je ticho. Ohlušující, drtivé ticho. Pak se stane něco nečekaného. V parku pláče cizí člověk. Automaticky se ptám: \"Jste v pořádku?\" A on začne vyprávět. Jeho příběh je můj příběh. Jeho bolest má bolest. Jeho osamělost má osamělost. V tu chvíli zdi padají. Nejsem ostrov - jsem vlna v oceánu. Všichni jsme vlny v tom samém oceánu. Oddělení na povrchu, spojení v hlubinách. Když to pochopím, osamělost se mění v sounáležitost. Energie, kterou jsem použil na stavění zdí, teď buduje mosty. A po těch mostech proudí život.",
        "storySummary": "Příběh ukazuje, jak uvědomění si vzájemné propojenosti překonává pocit izolace a vede k hlubokému pochopení společenství."
    },
    {
        "number": 6,
        "title": "Úspěch vs. Neúspěch",
        "frequency": "Frekvence 'Musím Být Úspěšný'",
        "core": "🏆 Úspěch je cesta, ne cíl.",
        "experience": "🛤️ Dnes se soustřeď na kroky, které tě vedou vpřed, ne na cíl.",
        "oxymoron": "⬆️ Neúspěch je jen úspěch v přípravě",
        "canon": "📚 Kdo se nebojí selhání, ten se nebojí ani úspěchu.",
        "catharsis": "🌈 Úleva z puštění potřeby být neustále úspěšný",
        "reality": "⏳ Úspěch přichází k těm, kteří vytrvají, ne k těm, kteří se nebojí selhání.",
        "irony": "😅 Snažíš se být úspěšný, ale zapomínáš na cestu, kterou kráčíš.",
        "sarcasm": "🙃 Jo, protože úspěch je vždycky tak snadný a rychlý.",
        "essence": "Skutečný úspěch je vnitřní svoboda a radost z cesty, ne vnější ocenění.",
        "story": "Pád, který mě naučil létat. Firma zkrachovala. Manželství v troskách. Zdraví v háji. Sedím mezi střepy svého \"úspěšného\" života a ptám se - kde jsem udělal chybu? Společnost mi říká, že jsem selhal. Přátelé se vyhýbají, jako by neúspěch byl nakažlivý. Sám sebe vidím jako loser. L jako Lidská troska. Ale v tom dně, kam už není jak padat, něco objevuji. Tlak je pryč. Masky spadly. Jsem nahý, ale skutečný. A překvapivě - svobodný. Začínám znovu. Tentokrát jinak. Ne pro uznání, ale pro radost. Ne pro peníze, ale pro smysl. A paradoxně - teď, když nehoním úspěch, úspěch začíná honit mě. Pochopil jsem - úspěch není cíl, ale vedlejší produkt. Když děláme, co nás naplňuje, když jsme v souladu sami se sebou, úspěch přichází sám. A ten pravý úspěch se neměří číslicemi na kontě, ale jiskrami v očích.",
        "storySummary": "Příběh ukazuje, jak pád a neúspěch mohou otevřít cestu k opravdovému naplnění, když člověk najde smysl a radost v samotné cestě, ne v cíli."
    },
    {
        "number": 7,
        "title": "Láska vs. Nenávist",
        "frequency": "Frekvence 'Nikdo Mě Nemá Rád'",
        "core": "❤️ Láska je nejmocnější silou ve vesmíru.",
        "experience": "💌 Dnes prokaž lásku někomu, kdo ji potřebuje, bez očekávání na oplátku.",
        "oxymoron": "💔 Nenávist je láska, která se ztratila v překladu",
        "canon": "📜 Kdo miluje, ten netrpí. Kdo nenávidí, ten trpí dvakrát.",
        "catharsis": "🌹 Úleva z puštění nenávisti a resentimentu",
        "reality": "🌍 Svět je plný lásky, jen ji musíme umět vidět.",
        "irony": "😏 Miluješ, ale zároveň se bojíš zranění.",
        "sarcasm": "🙄 Jo, protože nenávist nikdy nikomu nepřinesla žádné problémy.",
        "essence": "Láska a soucit léčí, nenávist nás poutá k bolesti a minulosti.",
        "story": "Jed, který piju sám. Nenávidím ho. Každé ráno, když vidím jeho tvář, cítím, jak mi žaludeční šťávy leptají vnitřnosti. Ublížil mi. Zradil. Zničil. Nosím tu nenávist jako těžký batoh. Kam jdu, tam ji táhnu. Otrávuje mi jídlo, kazí spánek, zabarvuje svět do šeda. Myslím, že trestám jeho, ale trpím jen já. Jednoho dne potkám jeho dítě. Má jeho oči, ale úsměv nevinnosti. A něco ve mně praská. Vidím ho jako malého kluka. Vidím jeho zranění, která ho dovedla k tomu, že zranil mě. Nenávist je těžká. Položím ji. Ne pro něj - pro sebe. V tom momentě, kdy odpouštím, cítím lehkost. Energie, kterou jsem marnil nenávistí, se mění v soucit. Ne jen s ním, ale se všemi. I se sebou. A v tom soucitu nacházím lásku, která hojí všechny rány.",
        "storySummary": "Příběh ukazuje, jak odpuštění a soucit proměňují tíhu nenávisti v lehkost a schopnost milovat i tam, kde byla bolest."
    },
    {
        "number": 8,
        "title": "Vděčnost vs. Nespokojenost",
        "frequency": "Frekvence 'Nikdy Nemám Dostačující'",
        "core": "🙏 Vděčnost otevírá dveře k hojnosti.",
        "experience": "🌻 Dnes vyjádři vděčnost za něco, co obvykle považuješ za samozřejmost.",
        "oxymoron": "🔄 Nespokojenost je vděčnost v obráceném pořadí",
        "canon": "📖 Kdo je vděčný za málo, tomu bude dáno hodně.",
        "catharsis": "🍂 Úleva z puštění pocitu nedostatku",
        "reality": "🌈 Hojnost je kolem nás, stačí ji jen spatřit.",
        "irony": "😅 Hledáš štěstí, ale zapomínáš být vděčný za to, co máš.",
        "sarcasm": "🙃 Jo, protože neustálé stěžování si na život vždycky pomůže.",
        "essence": "Vděčnost je klíčem k hojnosti a radosti, nespokojenost nás uzavírá do nedostatku.",
        "story": "Bohatství v kapkách rosy. \"Málo. Málo. Málo.\" Moje mantra. Malý byt. Malý plat. Malá dovolená. Život je seznam věcí, které nemám. Scrolluju Instagramem. Všichni mají víc. Lepší. Krásnější. Jsem černá díra nespokojenosti, která polyká radost a vyplivuje hořkost. Pak přijde nemoc. Ležím v nemocnici a najednou - dýchat je zázrak. Vidět je dar. Hýbat prsty privilegium. Věci, které jsem považoval za samozřejmé, září jako diamanty. Uzdravím se a něco si nesu s sebou. Ráno děkuju za probuzení. Za teplou sprchu. Za chuť kávy. Za úsměv pokladní. Začínám počítat požehnání místo nedostatků. A děje se magie - čím víc děkuju, tím víc mám za co děkovat. Vděčnost je magnet na hojnost. Energie nespokojenosti se mění v energii ocenění. A svět, který byl chudý, je najednou přeplněný dary.",
        "storySummary": "Příběh ukazuje, jak vděčnost za obyčejné věci proměňuje svět v místo plné darů a radosti, zatímco nespokojenost nás ochuzuje."
    },
    {
        "number": 9,
        "title": "Tradiční hodnoty vs. Moderní přístupy",
        "frequency": "Frekvence 'Musím Následovat Osvědčené Cesty'",
        "core": "🛤️ Každá cesta je dobrá, pokud tě vede vpřed.",
        "experience": "🌱 Dnes zkus něco nového, co tě vyvede z tvé komfortní zóny.",
        "oxymoron": "🔄 Nové je staré, které se vrátilo v novém kabátu",
        "canon": "📚 Kdo se bojí změny, zůstane navždy na místě.",
        "catharsis": "🌬️ Úleva z puštění zastaralých přesvědčení",
        "reality": "🏙️ Tradice jsou důležité, ale neměly by bránit pokroku.",
        "irony": "😅 Držíš se tradic, ale zapomínáš na jejich skutečný význam.",
        "sarcasm": "🙄 Jo, protože dělat věci 'jak se vždycky dělaly' je vždycky nejlepší přístup.",
        "essence": "Síla je v umění spojit to nejlepší z tradice i inovace, ne v lpění na starém nebo slepém následování nového.",
        "story": "Tanec mezi včera a zítra. \"Za mých časů...\" začíná otec každou větu. \"V moderní době...\" kontruje dcera. Stojím mezi nimi jako rozhodčí zápasu, který nikdo nemůže vyhrát. Tradice mě táhne dozadu - bezpečně, ale dusivě. Modernita láká dopředu - vzrušující, ale nejistá. Jsem roztrhaný mezi povinností a touhou, mezi \"měl bys\" a \"chci\". Pak vidím babičku na skateboardu. Sedmdesát let a jezdí v U-rampě. \"Tradice,\" směje se, \"je dělat věci s láskou. To ostatní jsou jen detaily.\" Pochopím - nemusím volit. Mohu tančit. Vzít moudrost předků a obléct ji do nových šatů. Vzít inovace a zakořenit je v časem prověřených hodnotách. V tom tanci mezi starým a novým nacházím svobodu. Energie, kterou jsem marnil bojem, teď tvoří most mezi generacemi. A na tom mostě se potkáváme všichni - staří i mladí, tradiční i moderní - a společně tvoříme něco, co je víc než součet částí.",
        "storySummary": "Příběh ukazuje, jak tanec mezi tradicí a modernitou přináší svobodu, rozvoj a propojení generací."
    },
    {
        "number": 10,
        "title": "Materiální úspěch vs. Duchovní naplnění",
        "frequency": "Frekvence 'Štěstí Přijde s Bohatstvím'",
        "core": "💰 Peníze jsou jen nástrojem, ne cílem.",
        "experience": "🧘 Dnes se zaměř na to, co tě skutečně naplňuje, ne na to, co ti přináší peníze.",
        "oxymoron": "🔄 Bohatství bez ducha je chudoba duše",
        "canon": "📖 Kdo hledá štěstí v materiálu, nenajde ho nikdy.",
        "catharsis": "🌌 Úleva z puštění materiálních pout",
        "reality": "🌱 Skutečné bohatství přichází zevnitř, ne z vnějších zdrojů.",
        "irony": "😏 Hromadíš majetek, ale ztrácíš to nejcennější - sebe sama.",
        "sarcasm": "🙃 Jo, protože být bohatý a nešťastný je vždycky lepší než být chudý a šťastný.",
        "essence": "Duchovní naplnění a smysl dávají životu hloubku, materiální úspěch sám o sobě nestačí.",
        "story": "Zlatá klec. Mám všechno. Dům. Auto. Investice. Počty na kontě rostou, ale štěstí ne. Jsem bohatý na peníze, chudý na čas. Mám vše, co jsem chtěl, ale nic, co potřebuji. V luxusním bytě sedím sám. Zlatá klec je pořád klec. Partner odešel - \"Miluješ peníze víc než mě.\" Děti volají jen, když potřebují. Přátelé? Kteří jsou opravdoví? V nemocnici, kde ležím s infarktem, všechno vypadá jinak. Sestra se směje. Má minimum, ale září. \"Jak to děláte?\" ptám se. \"Dělám, co miluji. A miluju, co dělám.\" Začínám znovu. Tentokrát jinak. Peníze jsou nástroj, ne pán. Hledám smysl, ne zisk. A paradox - když přestanu honit peníze pro peníze a začnu tvořit hodnotu, prosperita přichází sama. Ale tentokrát s ní přichází i klid. A v klidu nacházím to, co peníze nikdy nekoupí - pokoj duše.",
        "storySummary": "Příběh ukazuje, jak hledání smyslu a vnitřního bohatství přináší opravdové naplnění, zatímco honba za materiálním úspěchem vede k prázdnotě."
    },
    {
        "number": 11,
        "title": "Perfekcionismus vs. Přijetí nedokonalosti",
        "frequency": "Frekvence 'Musím Být Dokonalý'",
        "core": "🛠️ Dokonalost je nepřítel pokroku.",
        "experience": "🌈 Dnes přijmi své nedokonalosti jako součást své jedinečnosti.",
        "oxymoron": "🔄 Dokonalost je iluze, nedokonalost je realita",
        "canon": "📚 Kdo se snaží být dokonalý, ten nikdy nebude spokojený.",
        "catharsis": "🌊 Úleva z puštění potřeby být dokonalý",
        "reality": "🪞 Každý je jedinečný ve své nedokonalosti.",
        "irony": "😅 Snažíš se být dokonalý, ale zapomínáš, že jsi už teď jedinečný.",
        "sarcasm": "🙄 Jo, protože být dokonalý je vždycky tak snadné a dosažitelné.",
        "essence": "Autenticita a přijetí nedokonalosti otevírají cestu k blízkosti a radosti, perfekcionismus nás vzdaluje od sebe i druhých.",
        "story": "Krása v prasklinách. Každý detail musí být perfektní. E-mail přepisuju desetkrát. Projekt dodělávám do úmoru. Vztahy končí, protože \"nejsou ideální\". Život je nekonečná honba za nedosažitelným. Vyčerpání. Frustrace. Osamělost. Perfekcionismus sliboval dokonalost, ale dodal jen bolest. Jsem jako sochař, který tesá a tesá, až z mramoru nezbyde nic. Pak rozbijem svou oblíbenou vázu. Chci ji vyhodit, ale přítel ji slepí zlatem. \"Kintsugi,\" vysvětluje. \"Japonci věří, že praskliny dělají věci krásnější.\" Začínám vidět krásu v nedokonalosti. V zasmání uprostřed slova. V rozmazané lince. V spontánním objetí. Nedokonalost není chyba - je to podpis života. Když přijmu své praskliny, něco zázračného se stane - lidé se ke mně přibližují. Perfekce odpuzovala, lidskost přitahuje. Energie, kterou jsem marnil honěním dokonalosti, teď proudí do tvoření. A v tom tvoření, nedokonalém a krásném, nacházím pravdu - život není o dokonalosti, ale o autenticitě.",
        "storySummary": "Příběh ukazuje, jak krása a blízkost vznikají právě v nedokonalosti, zatímco honba za dokonalostí vede k osamění a vyčerpání."
    },
    {
        "number": 12,
        "title": "Závislost vs. Svoboda",
        "frequency": "Frekvence 'Nemohu Bez Toho Žít'",
        "core": "🔓 Svoboda je stav mysli, ne okolností.",
        "experience": "🕊️ Dnes se osvoboď od něčeho, co tě svazuje, a zažij pravou svobodu.",
        "oxymoron": "🔄 Závislost je otroctví, svoboda je nadvláda nad sebou samým",
        "canon": "📖 Kdo je svobodný ve svém nitru, ten je svobodný všude.",
        "catharsis": "🔥 Úleva z puštění závislostí a pout",
        "reality": "🌍 Svět je plný možností, stačí je jen vidět a využít.",
        "irony": "😏 Bojuješ za svobodu, ale sám se uvazuješ k řetězcům závislostí.",
        "sarcasm": "🙃 Jo, protože být svobodný je vždycky tak snadné, zvlášť když jsi na něčem závislý.",
        "essence": "Svoboda je stav mysli, který vzniká, když nejsme závislí na vnějších věcech a nacházíme hodnotu sami v sobě.",
        "story": "Řetězy, které jsem si ukoval sám. \"Nemůžu bez toho žít.\" Káva. Cigarety. Telefon. Práce. Partner. Každá závislost má jiné jméno, ale stejnou tvář - strach ze svobody. Ráno první myšlenka - kde to je? Večer poslední rituál - ještě jednou. Mezi tím tanec otroka s řetězy. Říkám si, že to kontroluju, ale vím, že lžu. Pak se stane něco nečekaného. Uvíznu na chatě bez signálu. Bez zásobů. Bez možnosti úniku. První den peklo. Druhý den peklo. Třetí den... klid? Objevuju sám sebe. Kdo jsem bez svých berlí? Překvapivě - jsem. Existuju. Dýchám. A jsem dost. Sám o sobě. Bez dodatků. Návrat do civilizace je jiný. Věci, které mě ovládaly, jsou jen věci. Mohu je mít, nebo nemít. Volit, ne být volen. Energie závislosti se mění v energii svobody. A v té svobodě nacházím paradox - když nejsem na ničem závislý, mohu si všechno opravdu užít.",
        "storySummary": "Příběh ukazuje, jak odpoutání od závislostí přináší klid, volnost a možnost skutečně si užívat život bez vnitřních pout."
    },
    {
        "number": 13,
        "title": "Hrdost vs. Pokora",
        "frequency": "Frekvence 'Musím Být Nejlepší'",
        "core": "👑 Hrdost tě může povznést, ale i srazit.",
        "experience": "🌿 Dnes buď hrdý na své úspěchy, ale nezapomínej na pokoru.",
        "oxymoron": "🔄 Pokora je síla, hrdost je slabost",
        "canon": "📚 Kdo je pokorný, ten je silný. Kdo je hrdý, ten padá.",
        "catharsis": "🍂 Úleva z puštění pýchy a nadutosti",
        "reality": "🪞 Skutečná síla spočívá v pokorném přístupu k životu.",
        "irony": "😅 Jsi hrdý na své úspěchy, ale zapomínáš, že jsi jen součástí celku.",
        "sarcasm": "🙄 Jo, protože být pyšný a arogantní je vždycky nejlepší cesta k úspěchu.",
        "essence": "Skutečná síla je v pokoře a uznání vlastní nedokonalosti. Hrdost může motivovat, ale i izolovat.",
        "story": "Pád z Olympu. Jsem na vrcholu. Šampion. Král svého malého království. Všichni se ke mně vzhlížejí. Jsem neporazitelný. Nesmrtelný. Božský. Hrdost mě nese jako křídla orla. Až do chvíle, kdy pád přijde. Vždycky přijde. Tvrdě. Bolestivě. Devastačně. Ležím mezi střepy své velikosti a nevím, jak jsem se sem dostal. Kde udělal chybu Ikarus mého ega? V nemocnici potkám uklízečku. Má klid v očích, kterého nemám já s všemi trofejemi. \"Jak to děláte?\" ptám se. \"Vím, že jsem malá součástka velkého stroje. A je mi to jedno. Dělám svou práci dobře a jsem v klidu.\" Pokora není ponížení. Je to realistický pohled na věci. Když sestoupím z trůnu pýchy, vidím svět jinak. Jsem součást, ne střed. A v tom poznání je mír. Energie arogance se mění v energii služby. A paradoxně - když přestanu chtít být nad všemi, lidé mě začnou respektovat víc.",
        "storySummary": "Příběh ukazuje, že skutečná síla je v pokoře a uznání vlastní nedokonalosti. Hrdost může motivovat, ale i izolovat. Pokora přináší blízkost a opravdovou vnitřní sílu."
    },
    {
        "number": 14,
        "title": "Závist vs. Ocenění",
        "frequency": "Frekvence 'Proč Oni a Ne Já?'",
        "core": "🌟 Ocenění úspěchů druhých tě obohacuje.",
        "experience": "👏 Dnes oceněním někoho jiného obohatíš nejen jeho, ale i sebe.",
        "oxymoron": "🔄 Závist je skrytá touha po uznání",
        "canon": "📖 Kdo umí ocenit druhé, ten je sám oceňován.",
        "catharsis": "🌈 Úleva z puštění závisti a resentimentu",
        "reality": "🌍 Každý má svou cestu, své úspěchy a neúspěchy.",
        "irony": "😏 Závidíš úspěch, ale nevidíš úsilí, které za ním stojí.",
        "sarcasm": "🙃 Jo, protože závist je vždycky lepší než ocenění a uznání.",
        "essence": "Ocenění druhých nás obohacuje, závist nás oslabuje a vzdaluje od radosti.",
        "story": "Zelená nemoc srdce. Scrolluju, srovnávám, trpím. Kolegyně dostala povýšení. Soused koupil nové auto. Kamarádka má dokonalý vztah. Každý jejich úspěch je můj neúspěch. Závist mě požírá zevnitř. Jsem jako černá díra, která polyká světlo ostatních. Jejich radost je má bolest. Jejich štěstí mé prokletí. Pak se něco změní. Přítel, kterému jsem záviděl úspěch, se zhroutí. Za fasádou úspěchu - deprese. Za úsměvem - slzy. Vidím, že jsem záviděl iluzí. Začínám cvičit nový sval - ocenění. \"Gratuluji!\" a myslím to. \"Jsem za tebe rád!\" a cítím to. Zpočátku to bolí, jako každé nové cvičení. Ale pak... Magie. Když oceňuji úspěch druhých, jako by se množil. Jejich radost se stává mou radostí. Jejich výhra mou výhrou. Energie závisti se mění v energii podpory. A v atmosféře vzájemného ocenění rosteme všichni.",
        "storySummary": "Příběh ukazuje, jak ocenění a podpora druhých proměňují závist v radost a posilují vztahy i vlastní pocit štěstí."
    },
    {
        "number": 15,
        "title": "Nuda vs. Inspirace",
        "frequency": "Frekvence 'Nic Mě Nebaví'",
        "core": "🎨 Inspirace je všude kolem, stačí otevřít oči.",
        "experience": "🌈 Dnes najdi inspiraci v něčem, co tě obvykle nudí.",
        "oxymoron": "🔄 Nuda je jen nedostatek představivosti",
        "canon": "📚 Kdo hledá inspiraci, ten ji vždy najde.",
        "catharsis": "🌊 Úleva z puštění pocitu nudy a apatie",
        "reality": "🌟 Svět je plný krásy a inspirace, stačí se jen dívat.",
        "irony": "😅 Říkáš, že se nudíš, ale ve skutečnosti jen ignoruješ krásu kolem sebe.",
        "sarcasm": "🙄 Jo, protože být nudný a bez inspirace je vždycky lepší než být nadšený a inspirovaný.",
        "essence": "Inspirace je všude kolem nás, stačí otevřít oči a být zvědavý.",
        "story": "Šedá mlha všednosti. Stejná cesta do práce. Stejné tváře. Stejné rozhovory. Život je nekonečná smyčka předvídatelnosti. Nuda mě balí do šedé mlhy. \"Nic mě nebaví.\" Moje mantra. Flákám se z aktivity na aktivitu jako včela bez květů. Všechno zkusím, ničemu nepropadnu. Jsem turista vlastního života. Pak zaslechnu rozhovor dvou důchodců. Nadšeně diskutují o mravencích. Mravencích! Sledují je hodiny. Znají jejich zvyky. Jsou fascinovaní. Zkusím to. Sednu na lavičku a pozoruji. Mravenci. Lidi. Mraky. A pomalu, jako svítání, přichází údiv. Každý list je jiný. Každý člověk příběh. Každý moment unikát. Inspirace nebyla pryč - jen jsem byl slepý. Když otevřu oči (skutečně otevřu), svět je nekonečná galerie zázraků. Energie nudy se mění v energii zvědavosti. A zvědavost je palivo života.",
        "storySummary": "Příběh ukazuje, jak otevřenost a zvědavost proměňují šedou rutinu v dobrodružství a svět plný zázraků."
    },
    {
        "number": 16,
        "title": "Pohodlí vs. Růst",
        "frequency": "Frekvence 'Je To Dobrý, Jak To Je'",
        "core": "🌱 Růst vyžaduje opuštění zóny pohodlí.",
        "experience": "🚀 Dnes udělej něco, co tě vyvede z tvé komfortní zóny.",
        "oxymoron": "🔄 Pohodlí je nepřítelem pokroku",
        "canon": "📖 Kdo se nebojí změny, roste. Kdo se bojí, zůstává na místě.",
        "catharsis": "🔥 Úleva z puštění strachu z neznáma",
        "reality": "⏳ Růst je proces, který vyžaduje čas a úsilí.",
        "irony": "😅 Snažíš se růst, ale bojíš se udělat krok vpřed.",
        "sarcasm": "🙃 Jo, protože zůstávat v pohodlí je vždycky nejlepší volba, zvlášť když chceš růst.",
        "essence": "Růst začíná až za hranicí komfortní zóny, pohodlí vede ke stagnaci.",
        "story": "Akvárium bezpečí. Moje komfortní zóna je jako teplé akvárium. Známé území. Předvídatelné proudy. Bezpečné stěny. Plavu v kruzích a říkám tomu život. \"Je to dobrý, jak to je.\" Ale v očích vidím něco jiného - touhu. Po dobrodružství. Po změně. Po něčem víc. Ale strach je silnější než touha. Pak akvárium praská. Ztráta práce. Konec vztahu. Něco, co mě vyhodí do neznámých vod. Panika. Nemůžu dýchat. Topu se. Ale pak - žábry se adaptují. Učím se plavat v oceánu. Je to těžší, nebezpečnější, ale... živější. Každý den jiný. Každý den růst. Každý den zázrak. Pochopil jsem - pohodlí je smrt za živa. Růst bolí, ale ta bolest je bolestí narození. Energie, kterou jsem použil na udržování status quo, teď používám na objevování. A v tom objevování nacházím sám sebe - ne toho, kým jsem byl, ale toho, kým se mohu stát.",
        "storySummary": "Příběh ukazuje, jak opuštění komfortní zóny a přijetí nejistoty vede k objevení vlastního potenciálu a živosti."
    },
    {
        "number": 17,
        "title": "Změna vs. Stagnace",
        "frequency": "Frekvence 'Všechno Zůstává Stejné'",
        "core": "🔄 Změna je jediná konstantní věc v životě.",
        "experience": "🍂 Dnes přijmi změnu jako přirozenou součást života.",
        "oxymoron": "⏳ Stagnace je smrt, změna je život",
        "canon": "📚 Kdo se nebojí změny, ten žije. Kdo se bojí, ten přežívá.",
        "catharsis": "🌊 Úleva z puštění strachu ze změny",
        "reality": "🌍 Svět se neustále mění, a my s ním.",
        "irony": "😅 Bojíš se změny, ale ve skutečnosti je změna tvým nejlepším přítelem.",
        "sarcasm": "🙄 Jo, protože stagnace a nuda jsou vždycky lepší než vzrušení a změna.",
        "essence": "Změna je jediná konstanta života, stagnace znamená úpadek.",
        "story": "Říčka, která se zastavila. Byl jsem říčka. Živá. Proudící. Měnící krajinu. Ale pak jsem se zastavil. Strach ze změny mě zmrazil. Stagnace je bezpečnější než proud. V klidu se nic nemění. Nic se neděje. Nic se nekazí. Ale také nic neroste. Postupně se měním v močál. Voda stojí. Zapáchá. Umírá. Život kolem mě plyne, ale já jsem nehybný. Ve své bezpečné stagnaci. Až přijde jarní povodeň. Síla změny mě prostě vezme. Chtěj nechtěj. Zpočátku se bojím. Kam mě to nese? Ale pak cítím svobodu. Jsem zase říčka. Živá. Proudící. Každá zatáčka překvapení. Každý kámen výzva. Energie stagnace se mění v energii toku. A v toku nacházím to, co jsem ztratil - život sám. Říčka, která se neboí měnit svůj směr, vytvoří nejkrásnější údolí.",
        "storySummary": "Příběh ukazuje, jak přijetí změny otevírá cestu k růstu a naplněnému životu, zatímco stagnace znamená přežívání."
    },
    {
        "number": 18,
        "title": "Únik vs. Konfrontace",
        "frequency": "Frekvence 'Raději Utéct'",
        "core": "🏃‍♂️ Únik není řešení, konfrontace ano.",
        "experience": "🛡️ Dnes čel svým obavám a problémům, místo abys před nimi utíkal.",
        "oxymoron": "🔄 Únik je krok zpět, konfrontace je krok vpřed",
        "canon": "📖 Kdo se nebojí čelit pravdě, ten je svobodný.",
        "catharsis": "🔥 Úleva z puštění potřeby utíkat",
        "reality": "🪞 Čelíme-li svým problémům, získáváme nad nimi moc.",
        "irony": "😅 Utíkáš před problémy, ale ve skutečnosti jim tím dáváš větší moc.",
        "sarcasm": "🙃 Jo, protože utíkat před problémy vždycky vyřeší situaci, zvlášť když se zhoršuje.",
        "essence": "Skutečná síla a svoboda přichází až s konfrontací a přijetím odpovědnosti, útěk je jen dočasná úleva.",
        "story": "Marathonec, který běží v kruhu. Mistrem úniku. Konflikt? Zmizím. Těžký rozhovor? Odkládám. Problémy? Dělám, že neexistují. Běžím, běžím, běžím... ale problémy běží se mnou. Myslím, že jsem chytrý. Vyhýbám se bolesti. Ale místo jedné velké bolesti žiju v tisíci malých. Strach z konfrontace je horší než konfrontace sama. Pak mě život zahne do kouta. Už není kam utéct. Musím se postavit. Třesu se. Potím se. Ale postavím se. A stane se něco nečekaného - problém není tak velký, jak se zdál. Konfrontace osvobozuje. Když řeknu pravdu, spadne tíha. Když vyřeším konflikt, uvolní se energie. Když čelím strachu, strach se rozpustí. Učím se stát. Ne útočit, ale neschovávat se. Energie úniku se mění v energii přítomnosti. A v té přítomnosti nacházím sílu řešit, ne řešení odkládat.",
        "storySummary": "Příběh ukazuje, jak konfrontace a přijetí odpovědnosti přináší úlevu, sílu a svobodu, zatímco útěk vede k většímu utrpení."
    },
    {
        "number": 19,
        "title": "Povrchnost vs. Hluboké porozumění",
        "frequency": "Frekvence 'To Je Jen Povrch'",
        "core": "🔍 Hluboké porozumění přichází s otevřeností a zvědavostí.",
        "experience": "📚 Dnes se snaž porozumět něčemu nebo někomu hlouběji, než obvykle.",
        "oxymoron": "🔄 Povrchnost je hluboká, hloubka je povrchní",
        "canon": "📖 Kdo se nebojí hloubky, ten najde poklad.",
        "catharsis": "🌊 Úleva z puštění povrchních soudů a předsudků",
        "reality": "🧠 Skutečné porozumění vyžaduje čas, trpělivost a otevřenost.",
        "irony": "😅 Snažíš se pochopit, ale tvé předsudky ti brání vidět pravdu.",
        "sarcasm": "🙄 Jo, protože soudit podle prvního dojmu je vždycky nejlepší způsob, jak porozumět.",
        "essence": "Skutečné porozumění a spojení vzniká až v odvaze jít do hloubky, povrchnost chrání jen zdánlivě.",
        "story": "Plachtění po hladině. Small talk. Prázdné fráze. Povrchní vztahy. Život je nekonečná party, kde všichni mluví, ale nikdo nic neříká. Jsem mistr konverzace o ničem. \"Jak se máš?\" \"Dobře.\" Lež. Oboustranná. Bojíme se hloubky jako žraloci. Co když tam dole něco je? Co když tam dole nic není? Pak potkám člověka, který se ptá jinak. \"Jak se opravdu máš?\" A čeká na odpověď. Nejdřív panika. Pak... úleva. Konečně mohu být skutečný. Začínám se potápět. Pod povrch. Do hloubky. Je to děsivé a krásné zároveň. V hloubce nacházím poklady - skutečné spojení, opravdové porozumění, autentické vztahy. Povrchnost je bezpečná, ale prázdná. Hloubka je riskantní, ale plná. Energie, kterou jsem marnil udržováním fasády, teď investuju do skutečného poznání. A v tom poznání nacházím nejenom druhé, ale i sám sebe.",
        "storySummary": "Příběh ukazuje, jak odvaha jít do hloubky a být autentický přináší naplnění a skutečné porozumění, zatímco povrchnost je prázdná."
    },
    {
        "number": 20,
        "title": "Idealismus vs. Realismus",
        "frequency": "Frekvence 'Svět Je Krásné Místo'",
        "core": "🌈 Idealismus dává životu smysl, realismus ho udržuje v chodu.",
        "experience": "⚖️ Dnes najdi rovnováhu mezi svými ideály a realitou.",
        "oxymoron": "🔄 Idealismus bez realismu je naivita, realismus bez idealismu je cynismus",
        "canon": "📚 Kdo žije jen v ideálech, ten se nikdy nedozví, co je skutečné.",
        "catharsis": "🌌 Úleva z puštění extrémních názorů a postojů",
        "reality": "🌍 Svět je složitý a plný paradoxů, přijmi je.",
        "irony": "😏 Snažíš se být realistický, ale zapomínáš na své sny a ideály.",
        "sarcasm": "🙃 Jo, protože být cynický a beznadějný je vždycky lepší než mít ideály a naději.",
        "essence": "Skutečná moudrost je v rovnováze idealismu a realismu, každý extrém je slepá ulička.",
        "story": "Růžové brýle a šedý svět. \"Svět je krásné místo!\" Moje mantra. Věřím v dobro. V lásku. V happy endy. Realita mě fackuje, ale já nosím růžové brýle s tvrdohlavostí osla. Zklamání střídá zklamání. Lidé nejsou andělé. Svět není pohádka. Život není spravedlivý. Brýle praskají, ale lepím je znovu a znovu. Pak přijde rána, kterou už nezalepím. Zrada od nejbližšího. Idealismus umírá a rodí se cynismus. Růžové brýle vyměňuji za černé. Svět je zlé místo. Tečka. Ale ani to není pravda. Svět není černobílý. Je barevný. Tisíc odstínů mezi ideálem a cynismem. Učím se vidět všechny barvy. Balance. Idealismus mi dává křídla, realismus kotvu. Potřebuju obojí. Energie, kterou jsem marnil bojem extrémů, teď používám na navigaci. A v té navigaci mezi snem a skutečností nacházím cestu - ne nejkratší, ale nejpravdivější.",
        "storySummary": "Příběh ukazuje, jak hledání rovnováhy mezi snem a skutečností vede k naplněnému a pravdivému životu."
    },
    {
        "number": 21,
        "title": "Sebeúcta vs. Sebevědomí",
        "frequency": "Frekvence 'Nejsem Dobrý Dost'",
        "core": "🌟 Sebevědomí je víra v sebe, sebeúcta je úcta k sobě.",
        "experience": "💪 Dnes si uvědom svou hodnotu a neboj se ji projevit.",
        "oxymoron": "🔄 Sebevědomí bez sebeúcty je arogance, sebeúcta bez sebevědomí je slabost",
        "canon": "📖 Kdo si váží sám sebe, ten je vážen i ostatními.",
        "catharsis": "🌊 Úleva z puštění nízkého sebevědomí a sebeúcty",
        "reality": "🪞 Skutečná síla spočívá v rovnováze mezi sebeúctou a sebevědomím.",
        "irony": "😅 Bojuješ za uznání, ale zapomínáš, že skutečné uznání přichází zevnitř.",
        "sarcasm": "🙄 Jo, protože mít nízké sebevědomí a sebeúctu je vždycky lepší než být sebevědomý a mít se rád.",
        "essence": "Skutečná síla a naplnění přichází z rovnováhy mezi sebevědomím a sebeúctou.",
        "story": "Zrcadlo, které ukazuje pravdu. Každé ráno stejný rituál. Stojím před zrcadlem a vidím selhání. Nejsem dost vysoký. Dost chytrý. Dost úspěšný. Dost... Hlasy kritiky v hlavě jsou hlasitější než budík. \"Nejsi dost dobrý.\" Honba za vnějším potvrzením. Pokud se ostatní usmějí, možná stojím za něco. Pokud mě pochválí, možná jsem v pořádku. Jsem jako žebrák u brány vlastního srdce. Pak potkám babičku v parku. Září. Ptám se proč. \"Protože jsem já,\" říká prostě. \"A to je zázrak sám o sobě.\" Začínám vidět zrcadlo jinak. Ne jako soudce, ale jako přítele. Vidím své tělo, které mě nese celý život. Své oči, které viděly tisíce východů slunce. Své ruce, které objaly ty, které miluji. Sebeúcta není arogance. Je to realismus. Když si vážím sebe, mohu si vážit i druhých. Energie sebepodceňování se mění v energii sebepřijetí. A v tom přijetí nacházím sílu být sám sebou - ne perfektní, ale skutečný.",
        "storySummary": "Příběh ukazuje, jak vnitřní respekt a víra v sebe přináší trvalou sílu, zatímco uznání zvenčí je pomíjivé."
    },
    {
        "number": 22,
        "title": "Odpovědnost vs. Obviňování",
        "frequency": "Frekvence 'To Není Moje Chyba'",
        "core": "🔑 Odpovědnost je klíčem k osobnímu růstu.",
        "experience": "🌱 Dnes přijmi odpovědnost za své činy a jejich důsledky.",
        "oxymoron": "🔄 Obviňování je útěk od odpovědnosti",
        "canon": "📖 Kdo se nebojí nést odpovědnost, ten roste.",
        "catharsis": "🔥 Úleva z puštění potřeby obviňovat ostatní",
        "reality": "🪞 Odpovědnost je znakem síly, ne slabosti.",
        "irony": "😏 Snažíš se uniknout odpovědnosti, ale ve skutečnosti tě to jen oslabuje.",
        "sarcasm": "🙃 Jo, protože obviňování a útěk před odpovědností vždycky vyřeší problémy.",
        "essence": "Odpovědnost přináší sílu a možnost změny, obviňování nás drží v pasti bezmoci.",
        "story": "Hra na oběť. \"To není moje chyba!\" Moje obranná mantra. Šéf je idiot. Partner nechápe. Rodiče zkazili. Společnost je proti mně. Jsem profesionální oběť. Obviňování je pohodlné. Nemusím nic měnit. Nejsem zodpovědný. Jsem jen ubohá oběť okolností. Ale oběti nemají moc. A já jsem bezmocný. Pak přijde moment prozření. Vidím vzor. V každém příběhu jsem jediná konstanta. Možná, jen možná, problém nejsou oni. Možná jsem to já. Těžké sousto. Ale s ním přichází něco nečekaného - moc. Když jsem zodpovědný, mohu měnit. Když jsem příčina, mohu být i řešení. Přestávám obviňovat. Začínám přebírat odpovědnost. Ne vinu - odpovědnost. Je to těžší, ale osvobozující. Energie obviňování se mění v energii tvoření. A najednou nejsem oběť svého života, ale jeho autor.",
        "storySummary": "Příběh ukazuje, jak přijetí odpovědnosti mění roli oběti v roli tvůrce vlastního života a přináší svobodu."
    },
    {
        "number": 23,
        "title": "Naděje vs. Beznaděj",
        "frequency": "Frekvence 'Už Není Cesty Zpět'",
        "core": "🌅 Naděje je světlo ve tmě, které nás vede vpřed.",
        "experience": "🌈 Dnes najdi naději v něčem, co tě trápí.",
        "oxymoron": "🔄 Bez naděje je naděje v beznaději",
        "canon": "📖 Kdo má naději, ten nikdy neztratí cestu.",
        "catharsis": "🌊 Úleva z puštění beznaděje a pesimismu",
        "reality": "🌍 Světlo vždy přichází po tmě, stačí vydržet.",
        "irony": "😅 Bojíš se, že ztratíš naději, ale ve skutečnosti ji nikdy neztratíš, pokud budeš hledat.",
        "sarcasm": "🙄 Jo, protože žít bez naděje je vždycky lepší než mít naději a být zklamaný.",
        "essence": "Naděje je vnitřní světlo, které nás vede vpřed i v temnotě, beznaděj je jen stín na cestě.",
        "story": "Světlo na konci tunelu. Tma. Všude tma. Ztratil jsem všechno - práci, zdraví, lásku. Sedím na dně a vím, že už není cesta nahoru. Beznaděj mě objímá jako stará přítelkyně. \"Už není cesty zpět.\" Opakuji to jako mantru. Vzdávám se. Ne dramaticky, ale tiše. Přestávám bojovat. Přestávám doufat. Přestávám. Pak vidím kytku. Roste v betonu. Žádná půda, žádná voda, žádná šance. A přesto kvete. Tvrdohlavě, krásně, nemožně kvete. Něco ve mně se zlomí. Ne já - beznaděj. Když kytka v betonu nevzdává, proč bych měl já? Začínám hledat skuliny. Malé. Nepatrné. Ale jsou tam. Naděje není slepý optimismus. Je to víra v možnost. I tu nejmenší. Energie beznaděje se mění v energii hledání. A kdo hledá, najde. Vždycky.",
        "storySummary": "Příběh ukazuje, jak i v beznaději lze najít světlo, pokud nepřestaneme hledat a věřit v možnost změny."
    },
    {
        "number": 24,
        "title": "Sny vs. Skutečnost",
        "frequency": "Frekvence 'To Se Nikdy Nestane'",
        "core": "🌌 Sny jsou mapou naší duše, skutečnost je cesta, kterou kráčíme.",
        "experience": "🛤️ Dnes se zaměř na své sny a na kroky, které tě k nim přivedou.",
        "oxymoron": "🔄 Skutečnost je snem, který se stal skutečností",
        "canon": "📚 Kdo sní, ten žije. Kdo nežije své sny, ten přežívá.",
        "catharsis": "🌈 Úleva z puštění omezení a strachu ze snění",
        "reality": "⏳ Sny se nesplní samy od sebe, je třeba za nimi jít.",
        "irony": "😏 Snažíš se žít v realitě, ale zapomínáš na své sny.",
        "sarcasm": "🙃 Jo, protože vzdát se svých snů je vždycky nejlepší volba, zvlášť když chceš být šťastný.",
        "essence": "Sny dávají životu směr, ale skutečnost se mění jen odvahou a konkrétními kroky.",
        "story": "Architekt vzdušných zámků. Žiju ve dvou světech. Ve dne pracuji v kanceláři, večer stavím říše. V hlavě jsem spisovatel, hudebník, cestovatel. V realitě jsem úředník s hypotékou. \"To se nikdy nestane.\" Sny jsou pro děti. Dospělí mají povinnosti. Ale čím víc sny potlačuji, tím hlasitěji křičí. Jsem rozpolcený mezi tím, kým jsem, a kým chci být. Pak potkám taxikáře. Má sedmdesát. \"Víš, co lituji?\" ptá se. \"Že jsem to nezkusil. Měl jsem sen otevřít restauraci. Celý život jsem čekal na správný čas. Ten nikdy nepřišel.\" Začínám budovat most. Malé kroky. Večerní kurz vaření. Blog o jídle. Catering pro přátele. Sny se pomalu stávají skutečností. Ne najednou, ale kousek po kousku. Pochopil jsem - sny nejsou únik ze skutečnosti. Jsou to mapy k lepší skutečnosti. Energie, kterou jsem marnil sněním, teď investuju do dělání. A skutečnost, obohacená o sny, je krásnější než jakýkoli vzdušný zámek.",
        "storySummary": "Příběh ukazuje, jak odvaha a konkrétní kroky proměňují sny v realitu a dávají životu smysl."
    },
    {
        "number": 25,
        "title": "Hlava vs. Srdce",
        "frequency": "Frekvence 'Musím Být Rozumný'",
        "core": "🧠 Srdce cítí, hlava myslí. Obě části jsou důležité.",
        "experience": "💖 Dnes naslouchej svému srdci, ale nezapomínej na rozum.",
        "oxymoron": "🔄 Rozum bez citu je krutost, cit bez rozumu je naivita",
        "canon": "📖 Kdo naslouchá oběma, ten najde rovnováhu.",
        "catharsis": "🌊 Úleva z puštění vnitřního konfliktu mezi srdcem a hlavou",
        "reality": "⚖️ Skutečná moudrost spočívá v rovnováze mezi citem a rozumem.",
        "irony": "😅 Snažíš se být rozumný, ale zapomínáš, co je skutečně důležité.",
        "sarcasm": "🙄 Jo, protože ignorování svých pocitů a emocí je vždycky nejlepší způsob, jak být šťastný a úspěšný.",
        "essence": "Harmonie mezi rozumem a citem přináší moudrost i radost, vnitřní konflikt vede k neklidu.",
        "story": "Válka uvnitř. Hlava říká ano, srdce křičí ne. Srdce touží, hlava varuje. Jsem bojiště jejich věčné války. Každé rozhodnutí je muka. \"Musím být rozumný.\" Ignoruju srdce. Dělám správné věci. Bezpečné věci. Logické věci. A pomalu umírám uvnitř. Pak přijde infarkt. Doslova. Srdce se bouří. \"Poslouchej mě!\" křičí. \"Nebo zemřeme oba!\" Na nemocničním lůžku přehodnocuji priority. Začínám hledat harmonii. Ne buď/nebo, ale i/a. Hlava naviguje, srdce pohání. Rozum plánuje, intuice inspiruje. Jsou to partneři, ne nepřátelé. V té harmonii nacházím moudrost. Nejlepší rozhodnutí přicházejí, když hlava a srdce tančí spolu. Energie vnitřního konfliktu se mění v energii jasnosti. A jasnost vede k činům, které dávají smysl i radost.",
        "storySummary": "Příběh ukazuje, jak spojení rozumu a citu vede k jasnosti, radosti a smysluplným rozhodnutím."
    },
    {
        "number": 26,
        "title": "Moc vs. Bezmoc",
        "frequency": "Frekvence 'Nemám Žádnou Moc'",
        "core": "🔋 Skutečná moc přichází zevnitř, ne z vnějších okolností.",
        "experience": "💪 Dnes si uvědom svou vnitřní sílu a moc.",
        "oxymoron": "🔄 Bezmoc je iluze, moc je realita",
        "canon": "📖 Kdo si je vědom své moci, ten je svobodný.",
        "catharsis": "🌊 Úleva z puštění pocitu bezmoci",
        "reality": "🌍 Svět je plný výzev, ale i příležitostí k prokázání síly.",
        "irony": "😏 Bojuješ za moc, ale ve skutečnosti ji už máš, jen ji nevyužíváš.",
        "sarcasm": "🙃 Jo, protože cítit se bezmocný je vždycky lepší než vzít svůj život do vlastních rukou.",
        "essence": "Moc nad svým životem začíná uvnitř, bezmoc je často jen iluze a výmluva.",
        "story": "Síla, kterou jsem měl vždycky. \"Nemůžu nic změnit.\" Jsem jen kolečko v mašině. Loutka na provázku. Systém je silnější. Okolnosti mocnější. Já? Bezvýznamný. Stěžuju si. Naříkám. Obviňuji. Ale nejednám. Bezmoc je pohodlná výmluva. Když nemám moc, nemám ani odpovědnost. Pak vidím babičku. Sama zasadila strom. \"Jeden strom?\" směju se. \"To nic nezmění.\" \"Možná,\" říká. \"Ale je to můj strom. A já jsem ho zasadila.\" Začínám hledat svou moc. Malou. Nenápadnou. Ale mou. Úsměv pro smutného kolegu. Pomoc sousedce s nákupem. Drobnosti? Možná. Ale jsou moje. Objevuji pravdu - moc není v ovládání světa. Je v ovládání své reakce na svět. Když změním sebe, měním svůj svět. A můj svět je součástí většího světa. Energie bezmoci se mění v energii konání. A tisíc malých konání může změnit všechno.",
        "storySummary": "Příběh ukazuje, jak i malé činy a změna postoje mohou proměnit pocit bezmoci v sílu a ovlivnit svět kolem nás."
    },
    {
        "number": 27,
        "title": "Vina vs. Odpouštění",
        "frequency": "Frekvence 'To Je Moje Chyba'",
        "core": "🕊️ Odpouštění osvobozuje duši.",
        "experience": "💌 Dnes odpusť někomu, kdo ti ublížil, a osvoboď svou duši.",
        "oxymoron": "🔄 Vina je stín, odpouštění je světlo",
        "canon": "📖 Kdo odpouští, ten žije dvakrát.",
        "catharsis": "🌈 Úleva z puštění pocitu viny a resentimentu",
        "reality": "🌍 Odpouštění není slabost, ale projev síly a moudrosti.",
        "irony": "😅 Nosíš v sobě vinu, ale ve skutečnosti je to jen kámen na tvé cestě.",
        "sarcasm": "🙄 Jo, protože odpouštění a puštění si je vždycky tak snadné a rychlé.",
        "essence": "Odpouštění přináší vnitřní svobodu, vina nás poutá k minulosti a brání novým začátkům.",
        "story": "Vězení, které jsem si postavil sám. Nosím vinu jako těžký kámen. Co jsem udělal. Co jsem neudělal. Komu jsem ublížil. Koho jsem zklamal. Každé ráno ten kámen zvedám a nesu celý den. \"To je moje chyba.\" Opakuji to jako modlitbu. Trestám se. Odepírám si radost. Nejsem hoden štěstí. Nejsem hoden lásky. Nejsem hoden... Pak potkám člověka, kterému jsem ublížil. Čekám hněv, ale on se usměje. \"Odpustil jsem ti dávno,\" říká. \"Kdy odpustíš ty sobě?\" Slzy. První krok je nejtěžší. Odpustit sobě. Ne omluvit, ne zapomenout, ale odpustit. Položit ten kámen. Nechat minulost být minulostí. Lehkost. Jako bych celý život nosil batoh plný kamenů a teď ho sundal. Energie, kterou jsem marnil nesením viny, se mění v energii soucitu. Se sebou i s druhými. A v tom soucitu nacházím něco, co jsem ztratil - schopnost začít znovu.",
        "storySummary": "Příběh ukazuje, jak odpuštění – zejména sobě – přináší úlevu, soucit a možnost začít znovu, zatímco vina nás tíží."
    },
    {
        "number": 28,
        "title": "Strach z neznáma vs. Odvaha k objevování",
        "frequency": "Frekvence 'Co Když Se Stane Něco Špatného'",
        "core": "🧭 Odvaha je klíčem k objevování nových horizontů.",
        "experience": "🌍 Dnes udělej krok do neznáma a objev něco nového.",
        "oxymoron": "🔄 Strach z neznáma je známkou touhy po poznání",
        "canon": "📖 Kdo se nebojí neznáma, ten objeví nové světy.",
        "catharsis": "🔥 Úleva z puštění strachu z neznáma",
        "reality": "⏳ Každý krok do neznáma je krokem k růstu a poznání.",
        "irony": "😅 Bojíš se neznáma, ale ve skutečnosti je neznámo plné možností.",
        "sarcasm": "🙃 Jo, protože zůstávat v bezpečí a nikdy neriskovat je vždycky nejlepší volba.",
        "essence": "Odvaha vykročit do neznáma otevírá nové možnosti, strach nás drží v bezpečí, ale i v kleci.",
        "story": "Za hranicí mapy. Moje mapa je malá. Dům, práce, oblíbená kavárna. Známé tváře, známé cesty, známé rituály. Za hranicí? Hic sunt dracones. Tady jsou draci. \"Co když se ztratím?\" Strach mě drží v kleci známého. Ale klec, i zlatá, je pořád klec. A já pomalu zapomínám, že mám křídla. Pak mě život kopne za hranici. Ztracená v cizím městě. Panika. Ale pak... zvědavost. Neznámé ulice vedou k nečekaným pokladům. Kavárna s nejlepší kávou. Park plný květů. Úsměv cizince. Začínám chodit za hranice dobrovolně. Nejdřív malé výlety. Pak větší. Každý krok do neznáma je krok k sobě. V neznámém objevuji, kdo jsem. Strach z neznáma se mění v vzrušení z objevování. Energie, kterou jsem použil na stavění zdí, teď používám na bourání hranic. A za těmi hranicemi? Ne draci, ale dobrodružství. A v dobrodružství nacházím život.",
        "storySummary": "Příběh ukazuje, jak každý krok za hranice známého přináší dobrodružství, růst a objevování nových možností."
    },
    {
        "number": 29,
        "title": "Přetvářka vs. Autenticita",
        "frequency": "Frekvence 'Musím Se Přizpůsobit'",
        "core": "🎭 Autenticita je klíčem k pravému spojení s ostatními.",
        "experience": "🤗 Dnes buď sám sebou a neboj se ukázat svou pravou tvář.",
        "oxymoron": "🔄 Přetvářka je sebevražda duše, autenticita je oslava života",
        "canon": "📖 Kdo je autentický, ten je svobodný.",
        "catharsis": "🌊 Úleva z puštění přetvářky a falešných masek",
        "reality": "🪞 Skutečné spojení přichází skrze autenticitu a upřímnost.",
        "irony": "😏 Snažíš se zapadnout, ale ve skutečnosti jsi už teď jedinečný.",
        "sarcasm": "🙄 Jo, protože být falešný a přetvařovat se je vždycky lepší než být sám sebou.",
        "essence": "Autenticita je klíčem ke svobodě a skutečnému spojení, přetvářka nás vzdaluje od sebe i druhých.",
        "story": "Maska, která přirostla. Nosím masky. Pro šéfa jsem perfektní zaměstnanec. Pro přátele vtipný společník. Pro rodiče hodné dítě. Tolik masek, že zapomínám, která tvář je moje. \"Musím se přizpůsobit.\" Ale čemu? Komu? Hraju tolik rolí, že jsem ztratil scénář svého života. Jsem herec, který zapomněl, že hraje. Pak maska praskne. Vyhoření. Nemohu dál. Nechci dál. Sedím nahý, bez masek, a čekám konec světa. Ale svět nekončí. Naopak. Lidé mě vidí. Skutečného. Rozbitého. Nedokonalého. A překvapivě - přijímají mě. Některé vztahy končí, ale ty skutečné se prohlubují. Autenticita děsí, ale osvobozuje. Když jsem sám sebou, přitahuji správné lidi. Energie přetvářky se mění v energii přítomnosti. A v té přítomnosti nacházím něco vzácného - sám sebe.",
        "storySummary": "Příběh ukazuje, jak odvaha být sám sebou přináší skutečné štěstí, svobodu a hlubší vztahy."
    },
    {
        "number": 30,
        "title": "Povinnost vs. Vášně",
        "frequency": "Frekvence 'Musím To Udělat'",
        "core": "🔥 Vášeň dává životu energii a smysl.",
        "experience": "🎨 Dnes dělej to, co tě baví a naplňuje, místo toho, co musíš.",
        "oxymoron": "🔄 Povinnost je vášeň bez radosti",
        "canon": "📖 Kdo následuje svou vášeň, ten nikdy nebude pracovat.",
        "catharsis": "🌈 Úleva z puštění pocitu povinnosti",
        "reality": "⏳ Skutečná vášeň přináší úspěch a naplnění.",
        "irony": "😅 Snažíš se plnit povinnosti, ale zapomínáš na to, co tě skutečně baví.",
        "sarcasm": "🙃 Jo, protože dělat to, co musíš, je vždycky lepší než dělat to, co miluješ.",
        "essence": "Vášeň dává životu energii a smysl, povinnost bez vášně vede k vyhoření.",
        "story": "Život na autopilota. \"Musím.\" Ráno musím vstát. Musím do práce. Musím zaplatit účty. Musím, musím, musím. Život je seznam povinností, které škrtám jako robot. Vášeň? To je luxus, který si nemůžu dovolit. Mám zodpovědnosti. Závazky. Nejsem tu pro zábavu, jsem tu pro přežití. Pak vidím kolegu umírat. Třicet let dělal, co musel. \"Víš, co mě mrzí?\" šeptá. \"Že jsem nikdy nedělal, co jsem chtěl. Čekal jsem na důchod. Teď je pozdě.\" Začínám hledat skuliny. Dvacet minut denně pro vášeň. Malování před prací. Psaní v polední pauze. Tanec místo televize. Malé ostrůvky radosti v moři povinností. Něco se mění. Povinnosti jsou pořád tu, ale nejsou všechno. Vášeň mi dává energii zvládat povinnosti. Energie rezignace se mění v energii nadšení. A život, obohacený o vášeň, přestává být přežíváním a stává se žitím.",
        "storySummary": "Příběh ukazuje, jak i malá dávka vášně dokáže proměnit rutinu v radost a naplnění, zatímco život na autopilota vede k vyhoření."
    },
    {
        "number": 31,
        "title": "Bezpečí vs. Dobrodružství",
        "frequency": "Frekvence 'Raději Zůstanu Doma'",
        "core": "🧗‍♂️ Dobrodružství obohacuje život o nezapomenutelné zážitky.",
        "experience": "🌄 Dnes vyraž na dobrodružství, i když to znamená opustit svou komfortní zónu.",
        "oxymoron": "🔄 Bezpečí je iluze, dobrodružství je realita",
        "canon": "📖 Kdo se nebojí riskovat, ten zažije skutečné bohatství života.",
        "catharsis": "🔥 Úleva z puštění strachu z neznáma a rizika",
        "reality": "🌍 Svět je plný dobrodružství, stačí je jen objevit.",
        "irony": "😅 Bojíš se dobrodružství, ale ve skutečnosti je to právě dobrodružství, co dává životu šťávu.",
        "sarcasm": "🙃 Jo, protože zůstávat v bezpečí a nikdy neriskovat je vždycky nejlepší volba.",
        "essence": "Bezpečí je často jen iluze, která nás chrání před nejistotou, ale skutečné bohatství života přichází až s odvahou riskovat a vydat se za dobrodružstvím.",
        "story": "Život v bublině. Můj život je bezpečnostní protokol. Stejná cesta. Pojištění na všechno. Plán B, C až Z. Riziko je nepřítel číslo jedna. Bezpečí nade vše. \"Raději zůstanu doma.\" Ale doma je nuda. Předvídatelnost. Pomalá smrt. Čtu o dobrodružstvích druhých a říkám si, že to není pro mě. Pak bublina praskne. Firma zkrachuje. Jistota se rozplyne. Jsem vyhozený do světa bez záchranné sítě. Panika. Ale pak... vzrušení? Poprvé v životě nevím, co bude zítra. A je to... osvěžující? Začínám dělat věci, které jsem nikdy neudělal. Protože proč ne? Co mám ztratit? Objevuji - bezpečí je iluze. Život je ze své podstaty nejistý. Když to přijmu, strach se mění v vzrušení. Energie, kterou jsem marnil budováním zdí, teď používám na stavění křídel. A s křídly můžu létat.",
        "storySummary": "Příběh ukazuje, že bezpečí je často jen iluze, zatímco dobrodružství a ochota riskovat přináší do života radost, růst a svobodu."
    },
    {
        "number": 32,
        "title": "Sebeobětování vs. Sebepéče",
        "frequency": "Frekvence 'Musím Pomáhat Ostatním'",
        "core": "💖 Sebepéče není sobectví, je to nutnost.",
        "experience": "🛁 Dnes si dopřej čas na sebe a na to, co tě těší.",
        "oxymoron": "🔄 Sebeobětování je sebevražda duše, sebe-péče je obnova duše",
        "canon": "📖 Kdo se stará o sebe, ten může lépe pomáhat ostatním.",
        "catharsis": "🌊 Úleva z puštění pocitu viny za péči o sebe",
        "reality": "🌱 Skutečná péče o sebe přináší sílu a energii.",
        "irony": "😏 Snažíš se pomáhat ostatním, ale zapomínáš na sebe.",
        "sarcasm": "🙄 Jo, protože obětovat se pro ostatní je vždycky lepší než se mít rád a pečovat o sebe.",
        "essence": "Sebepéče je základem zdravých vztahů i pomoci druhým, sebeobětování vede k vyčerpání.",
        "story": "Mučedník vlastního života. Dávám všechno všem. Čas. Energii. Lásku. Peníze. Jsem studna, ze které všichni čerpají. \"Nejdřív ostatní, pak já.\" Ale to \"pak\" nikdy nepřijde. \"Musím pomáhat ostatním.\" Je to moje identita. Zachránce. Pomocník. Ten, na koho se můžete spolehnout. Ale kdo pomůže mně? Pak se zhroutím. Vyhoření. Prázdno. Studna vyschla. Nemám co dát, protože nemám co mít. Ležím na dně a nikdo nepřichází. Všichni jsou zvyklí brát, ne dávat. Učím se nové slovo - ne. \"Ne, dnes nemůžu.\" \"Ne, potřebuju čas pro sebe.\" Zpočátku se cítím provinile. Ale pak přichází úleva. Sebepéče není sobectví. Je to údržba. Když se starám o sebe, mám co dávat. Energie sebeobětování se mění v energii rovnováhy. A z plné studny se čerpá lépe než z prázdné.",
        "storySummary": "Příběh ukazuje, jak péče o sebe přináší sílu a rovnováhu, zatímco sebeobětování vede k prázdnotě a vyhoření."
    },
    {
        "number": 33,
        "title": "Kritika vs. Podpora",
        "frequency": "Frekvence 'Nikdy To Nebude Dobrý'",
        "core": "🌱 Podpora je semínko, které přináší ovoce.",
        "experience": "🍏 Dnes buď pro někoho oporou a povzbuzením.",
        "oxymoron": "🔄 Kritika je skrytá podpora, podpora je otevřená kritika",
        "canon": "📖 Kdo podporuje, ten je sám podporován.",
        "catharsis": "🌈 Úleva z puštění negativních myšlenek a kritik",
        "reality": "🌍 Každý potřebuje občas povzbudit a podpořit.",
        "irony": "😅 Kritizuješ, ale ve skutečnosti toužíš po podpoře.",
        "sarcasm": "🙃 Jo, protože být kritický a negativní je vždycky lepší než být pozitivní a podporující.",
        "essence": "Podpora a povzbuzení jsou živnou půdou pro růst, kritika bez empatie vede k nejistotě.",
        "story": "Sudce, který zapomněl na soucit. \"To je špatně.\" Moje oblíbená věta. Jsem mistr hledání chyb. V sobě, v druhých, ve světě. Kritika je můj jazyk lásky. Myslím si, že tak pomáhám. Ale kolem mě všichni chřadnou. Partner se odstěhuje. \"Nikdy nejsem dost dobrý,\" říká. Děti telefonují stále méně. Kolegové se vyhýbají. \"Proč?\" ptám se. Přece jen chci, aby byli lepší. Pak vidím učitelku. Dítě nakreslí křivou čáru. \"Krásná čára!\" říká. \"Podívej, jak zajímavě se vlní.\" Dítě září. Začínám experimentovat. Místo \"špatně\" říkám \"zajímavý pokus\". Místo \"nezvládneš to\" říkám \"zkusíme to jinak\". Magie. Lidé se ke mně vracejí. Rostou. Energie kritiky se mění v energii podpory. A v atmosféře podpory kvetou všichni - včetně mě.",
        "storySummary": "Příběh ukazuje, jak podpora a povzbuzení rozvíjejí odvahu a růst, zatímco kritika bez empatie vede k nejistotě."
    },
    {
        "number": 34,
        "title": "Úspěch podle společnosti vs. Úspěch podle sebe",
        "frequency": "Frekvence 'Musím Být Úspěšný Podle Ostatních'",
        "core": "🏆 Skutečný úspěch je vnitřní pocit naplnění, ne vnější uznání.",
        "experience": "🌈 Dnes si definuj úspěch po svém, nezávisle na názorech ostatních.",
        "oxymoron": "🔄 Úspěch je cesta, ne cíl. Cíl je jen iluze úspěchu",
        "canon": "📖 Kdo hledá úspěch venku, nenajde ho nikdy.",
        "catharsis": "🌊 Úleva z puštění potřebnosti být úspěšný podle společnosti",
        "reality": "🪞 Skutečný úspěch přichází zevnitř, když následuješ svou pravou cestu.",
        "irony": "😏 Snažíš se být úspěšný podle ostatních, ale zapomínáš na to, co tě skutečně činí šťastným.",
        "sarcasm": "🙄 Jo, protože být úspěšný podle společnosti je vždycky lepší než být šťastný a spokojený sám se sebou.",
        "essence": "Úspěch podle sebe přináší naplnění, úspěch podle ostatních vede k prázdnotě.",
        "story": "Cizí sen. Žiju checklist cizích očekávání. Vysoká škola - check. Dobrá práce - check. Manželství - check. Dům - check. Ale proč se cítím tak prázdný? \"Musím být úspěšný podle ostatních.\" Ale čí život žiju? Rodiče jsou hrdí. Společnost souhlasí. Jen já uvnitř křičím. Pak potkám bezdomovce. Byl právník. Měl všechno. \"Proč jsi to vzdal?\" ptám se. \"Protože jsem žil cizí sen,\" říká. \"Teď žiju svůj. Chudý, ale svůj.\" Začínám se ptát - co je MŮJ úspěch? Ne jejich. Můj. Odpovědi překvapují. Nejsou o penězích. O titulech. Jsou o smyslu. O radosti. O klidu. Měním kurz. Pomalu. Někteří nechápou. Někteří odsuzují. Ale já? Poprvé v životě se ráno těším na den. Energie honění cizích snů se mění v energii naplňování těch svých. A úspěch? Ten přichází sám - když děláme, co nás opravdu naplňuje.",
        "storySummary": "Příběh ukazuje, jak nalezení vlastního smyslu a odvaha jít vlastní cestou přináší radost a naplnění."
    },
    {
        "number": 35,
        "title": "Strach z odmítnutí vs. Sebevědomí v odmítnutí",
        "frequency": "Frekvence 'Co Když Mě Odradí'",
        "core": "🛡️ Sebevědomí tě chrání před strachem z odmítnutí.",
        "experience": "💪 Dnes se postav svému strachu z odmítnutí a překonej ho.",
        "oxymoron": "🔄 Odmítnutí je příležitost k růstu, strach z odmítnutí je jeho překážkou",
        "canon": "📖 Kdo se nebojí odmítnutí, ten roste.",
        "catharsis": "🔥 Úleva z puštění strachu z odmítnutí",
        "reality": "🌱 Každé odmítnutí je krokem k něčemu lepšímu.",
        "irony": "😅 Bojíš se odmítnutí, ale ve skutečnosti tě odmítnutí posiluje.",
        "sarcasm": "🙃 Jo, protože bát se odmítnutí a nikdy neriskovat je vždycky nejlepší volba.",
        "essence": "Odmítnutí je příležitost k růstu a posílení sebevědomí, strach nás jen brzdí.",
        "story": "Ne, které osvobozuje. \"Co když řeknou ne?\" Paralýza. Raději se neptám. Nežádám. Neriskuji. Žiju v bezpečí své komfortní zóny, kde je každé ano jisté, protože se na nic neptám. Strach z odmítnutí mě ovládá. Každé ne je rána. Potvrzení, že nejsem dost dobrý. Že si to nezasloužím. Že... Pak přijde den, kdy musím. Žádost o práci snů. Třesu se. Ptám se. \"Ne.\" Svět nekončí. Slunce vychází. Já dýchám. Něco se zlomí. Ne já - strach. Začínám sbírat \"ne\" jako trofeje. Každé ne mě učí. Posiluje. Přibližuje k tomu správnému \"ano\". Odmítnutí není o mně. Je o souladu. Když něco není pro mě, je to pro někoho jiného. A něco jiného je pro mě. Energie strachu z odmítnutí se mění v energii hledání. A kdo hledá a nebojí se \"ne\", najde své \"ano\".",
        "storySummary": "Příběh ukazuje, jak každé odmítnutí posiluje odvahu a vede k nalezení vlastního 'ano'."
    },
    {
        "number": 36,
        "title": "Nedostatek času vs. Dostatek času",
        "frequency": "Frekvence 'Nikdy Nemám Čas'",
        "core": "⏳ Čas je relativní, jeho nedostatek je iluze.",
        "experience": "🕰️ Dnes si najdi čas na to, co je pro tebe skutečně důležité.",
        "oxymoron": "🔄 Nedostatek času je přebytek času v jiném kabátu",
        "canon": "📖 Kdo si váží času, ten má času dost.",
        "catharsis": "🌊 Úleva z puštění pocitu nedostatku času",
        "reality": "🌍 Čas je tvůj spojenec, ne nepřítel.",
        "irony": "😏 Stěžuješ si na nedostatek času, ale ve skutečnosti jen špatně hospodaříš se svým časem.",
        "sarcasm": "🙄 Jo, protože nikdy nemít čas je vždycky lepší než mít čas a nevyužít ho.",
        "essence": "Dostatek času vzniká z jasných priorit a přítomnosti, nedostatek je často iluze.",
        "story": "Hodiny, které lžou. \"Nemám čas!\" Moje mantra. Běžím od úkolu k úkolu jako křeček v kolečku. Čas je nepřítel, který mi uniká mezi prsty. Jsem zaneprázdněný. Důležitý. Nepostradatelný. Ale také vyčerpaný. Vystresovaný. Nešťastný. Čas mám na všechno kromě života. Pak onemocním. Ležím. Nemohu nic. Jen být. A překvapivě - čas se zastaví. Ne hodiny, ale ten spěch. V klidu nemoci objevuji, co jsem ztratil. Uzdravím se jiný. Říkám ne zbytečnostem. Říkám ano přítomnosti. Objevuji, že čas je jako voda - přizpůsobí se nádobě. Když spěchám, je ho málo. Když jsem přítomný, je ho dost. Energie spěchu se mění v energii přítomnosti. A v přítomnosti je vždycky dost času na to důležité. Paradox - čím míň spěchám, tím víc stihnu. Čím víc jsem tady a teď, tím víc času mám.",
        "storySummary": "Příběh ukazuje, jak změna priorit a přítomnost přináší dostatek času na to, co je opravdu důležité."
    },
    {
        "number": 37,
        "title": "Přetížení vs. Pohodlí",
        "frequency": "Frekvence 'Mám Příliš Mnoho Povinností'",
        "core": "⚖️ Rovnováha mezi povinnostmi a odpočinkem je klíčem k pohodě.",
        "experience": "🧘 Dnes si naplánuj čas na odpočinek a regeneraci.",
        "oxymoron": "🔄 Přetížení je pohodlí v extrému",
        "canon": "📖 Kdo se nebojí odpočinku, ten je silný.",
        "catharsis": "🌊 Úleva z puštění pocitu přetížení",
        "reality": "⏳ Odpočinek není lenost, je to nutnost.",
        "irony": "😅 Snažíš se být produktivní, ale zapomínáš na důležitost odpočinku.",
        "sarcasm": "🙃 Jo, protože být přetížený a ve stresu je vždycky lepší než být v pohodě a vyrovnaný.",
        "essence": "Rovnováha mezi povinnostmi a odpočinkem je klíčem k pohodě, přetížení je často volba.",
        "story": "Jonglér, kterému padají míčky. Žongluju. Práce, rodina, přátelé, koníčky, zdraví. Přidávám míčky, dokud... všechny nepadají. Jsem mistr multitaskingu, který nic nedokončí. \"Mám příliš mnoho povinností.\" Ale kdo mi je dal? Společnost? Nebo já sám? Jsem závislý na být zaneprázdněný. Je to moje identita. Pak se zhroutím. Burn-out. Nemůžu zvednout ani jeden míček. Ležím mezi střepy svých ambicí a ptám se - proč? V tichu pádu slyším odpověď. Ne všechny míčky jsou stejně důležité. Některé jsou skleněné - rodina, zdraví. Některé gumové - skáčou, když padnou. Učím se prioritizovat. Méně míčků, ale držím je pevně. Energie chaosu se mění v energii soustředění. A v tom soustředění nacházím něco, co jsem ztratil - klid. A v klidu - sílu dělat věci dobře, ne jen rychle.",
        "storySummary": "Příběh ukazuje, jak odvaha odpočívat a prioritizovat přináší klid, sílu a skutečnou pohodu."
    },
    {
        "number": 38,
        "title": "Nespokojenost vs. Spokojenost",
        "frequency": "Frekvence 'Nikdy Nejsem Spokojený'",
        "core": "😊 Spokojenost je stav mysli, ne okolností.",
        "experience": "🌼 Dnes najdi důvod k spokojenosti v maličkostech.",
        "oxymoron": "🔄 Nespokojenost je spokojenost v obráceném pořadí",
        "canon": "📖 Kdo je spokojený s málem, tomu bude dáno hodně.",
        "catharsis": "🌊 Úleva z puštění pocitu nespokojenosti",
        "reality": "🌈 Štěstí a spokojenost přicházejí z uvnitř, ne z vnějších okolností.",
        "irony": "😅 Hledáš spokojenost venku, ale ve skutečnosti je uvnitř tebe.",
        "sarcasm": "🙄 Jo, protože být nespokojený a neustále si stěžovat je vždycky lepší než být spokojený a šťastný.",
        "essence": "Spokojenost je volba vnímat hodnotu přítomného okamžiku, nespokojenost pramení z neustálého srovnávání a touhy po víc.",
        "story": "Díra, kterou nelze zaplnit. \"Nikdy to není dost.\" Větší byt. Lepší auto. Hezčí partner. Jsem jako díra, kterou nelze zaplnit. Čím víc mám, tím víc chci. Srovnávám. Instagram je moje peklo. Všichni mají víc. Lepší. Jsem věčně druhý v závodě, který nemá cíl. Pak přijde moment. Západ slunce. Šálek čaje. Nic speciálního. Ale najednou - všechno. V té obyčejné chvíli cítím něco neobyčejného - dost. Začínám cvičit spokojenost. Ne rezignaci - spokojenost. Vděčnost za to, co je. Ranní káva - zázrak. Teplá postel - luxus. Zdravé tělo - poklad. Nespokojenost byla žízeň, kterou nelze uhasit pitím moře. Spokojenost je studánka uvnitř. Energie věčného hledání se mění v energii přítomnosti. A v přítomnosti objevuji pravdu - mám všechno, co potřebuji. Vždycky jsem měl.",
        "storySummary": "Příběh ukazuje, jak vděčnost a přítomnost proměňují nespokojenost v pocit naplnění a štěstí."
    },
    {
        "number": 39,
        "title": "Ztráta vs. Zisk",
        "frequency": "Frekvence 'Mám Strach, Že Ztratím'",
        "core": "📉 Ztráta je příležitostí k novému začátku.",
        "experience": "🌱 Dnes se zaměř na to, co můžeš získat, místo toho, co můžeš ztratit.",
        "oxymoron": "🔄 Zisk je ztráta v přestrojení",
        "canon": "📖 Kdo se nebojí ztráty, ten získá.",
        "catharsis": "🔥 Úleva z puštění strachu ze ztráty",
        "reality": "🌍 Každý konec je novým začátkem, stačí se na to dívat z jiné perspektivy.",
        "irony": "😏 Bojíš se ztráty, ale ve skutečnosti je ztráta často požehnáním v přestrojení.",
        "sarcasm": "🙃 Jo, protože bát se ztráty a nikdy neriskovat je vždycky nejlepší volba.",
        "essence": "Každá ztráta otevírá prostor pro nový začátek a růst, strach nás jen svazuje.",
        "story": "Prázdné ruce, plné srdce. Držím křečovitě. Vztahy, věci, představy. Strach ze ztráty mě ovládá. Co když přijdu o práci? O partnera? O zdraví? Žiju v neustálém napětí. \"Musím udržet, co mám.\" Ale čím víc držím, tím víc mi uniká. Vztahy dusím. Věci mě vlastní. Jsem vězeň vlastního majetku. Pak přijde ztráta. Velká. Bolestivá. Devastující. Pláču nad prázdnýma rukama. Ale v té prázdnotě něco objevuji - prostor. Prostor pro nové. Ztráta starého vztahu - prostor pro lepší. Ztráta práce - prostor pro poslání. Ztráta iluzí - prostor pro pravdu. Učím se držet lehce. Milovat bez lpění. Mít bez vlastnění. Energie strachu ze ztráty se mění v energii otevřenosti. A otevřené ruce mohou přijímat. Prázdné ruce, ale plné srdce.",
        "storySummary": "Příběh ukazuje, jak pouštění a otevřenost novému přináší růst, nové možnosti a naplnění."
    },
    {
        "number": 40,
        "title": "Omezení vs. Možnosti",
        "frequency": "Frekvence 'Nemám Žádné Možnosti'",
        "core": "🔓 Každé omezení je příležitostí k objevení nových možností.",
        "experience": "🌈 Dnes hledej možnosti tam, kde je obvykle nevidíš.",
        "oxymoron": "🔄 Omezení jsou možnosti v přestrojení",
        "canon": "📖 Kdo vidí možnosti, ten je nikdy neztratí.",
        "catharsis": "🌊 Úleva z puštění pocitu omezení",
        "reality": "🌍 Svět je plný možností, stačí je jen vidět a využít.",
        "irony": "😅 Snažíš se uniknout omezením, ale ve skutečnosti tě omezují jen tvé vlastní myšlenky.",
        "sarcasm": "🙄 Jo, protože mít omezené možnosti je vždycky lepší než mít neomezené možnosti a nevědět, co s nimi.",
        "essence": "Omezení jsou výzvou k objevení nových cest, skutečná svoboda a tvořivost začíná v hlavě.",
        "story": "Vězení bez mříží. \"Nemám na vybranou.\" Jsem oběť okolností. Systému. Osudu. Možnosti jsou pro jiné - bohaté, mladé, šťastné. Já mám jen omezení. Stěžuju si. Na vládu. Na ekonomiku. Na štěstí druhých. Jsem expert na důvody, proč něco nejde. Mistrem výmluv. Pak potkám vozíčkáře. Horolezce. \"Jak?\" ptám se. \"Hledám, co můžu, ne co nemůžu,\" směje se. \"Omezení jsou jen výzvy v přestrojení.\" Začínám vidět jinak. Nemám peníze - mám kreativitu. Nemám čas - mám priority. Nemám možnosti - mám volby. Vždycky jsou volby. Omezení se stávají rámcem, ne vězením. V rámci nacházím svobodu. Energia stěžování se mění v energii hledání řešení. A řešení jsou všude - stačí změnit pohled.",
        "storySummary": "Příběh ukazuje, jak změna pohledu a hledání možností proměňuje omezení v rámec svobody a tvořivosti."
    },
    {
        "number": 41,
        "title": "Pochybnosti vs. Víra",
        "frequency": "Frekvence 'Nevěřím, Že To Dokážu'",
        "core": "🙏 Víra v sebe je prvním krokem k úspěchu.",
        "experience": "🌟 Dnes věř v sebe a ve své schopnosti.",
        "oxymoron": "🔄 Pochybnosti jsou víra v neúspěch",
        "canon": "📖 Kdo věří, ten dokáže.",
        "catharsis": "🔥 Úleva z puštění pochybností a strachu z neúspěchu",
        "reality": "⏳ Víra a vytrvalost vedou k úspěchu.",
        "irony": "😅 Bojíš se neúspěchu, ale ve skutečnosti je neúspěch jen příležitostí k učení a růstu.",
        "sarcasm": "🙃 Jo, protože nevěřit si a bát se selhání je vždycky lepší než mít víru v sebe a uspět.",
        "essence": "Víra v sebe a odvaha rozhodovat se i s rizikem chyby jsou klíčem k úspěchu a vnitřní jistotě, pochyby nás brzdí.",
        "story": "Hlas, který šeptá 'nedokážeš'. \"Nevěřím, že to dokážu.\" Pochybnosti jsou můj stálý společník. Před každým krokem šeptají - jsi malý, slabý, neschopný. A já jim věřím. Paralýza analýzou. Plánuju, ale nejednám. Sním, ale nezkouším. Pochybnosti mě drží v bezpečí nečinnosti. Nemůžu selhat, když to nezkusím. Pak vidím dítě učit se chodit. Padá. Vstává. Padá. Vstává. Žádné pochybnosti. Jen víra, že to půjde. A jde to. Začínám jednat navzdory pochybnostem. Malé kroky. S každým krokem pochybnosti slábnou. Ne proto, že mizí, ale proto, že je překonávám. Víra není absence pochybností. Je to jednání navzdory nim. Energie pochybností se mění v energii odvahy. A odvaha je jediné, co potřebuju. Odvaha zkusit. Odvaha selhat. Odvaha zkusit znovu.",
        "storySummary": "Příběh ukazuje, jak odvaha jednat navzdory pochybnostem vede k růstu, úspěchu a vnitřní síle."
    },
    {
        "number": 42,
        "title": "Závislost na názorech ostatních vs. Sebevědomí",
        "frequency": "Frekvence 'Co Si O Mně Myslí Ostatní?'",
        "core": "🛡️ Sebevědomí tě chrání před vlivem názorů ostatních.",
        "experience": "💪 Dnes se zaměř na to, co si o sobě myslíš ty, ne ostatní.",
        "oxymoron": "🔄 Závislost na názorech je svoboda v otroctví",
        "canon": "📖 Kdo si váží sám sebe, ten není závislý na názorech ostatních.",
        "catharsis": "🌊 Úleva z puštění potřeby být schválen ostatními",
        "reality": "🪞 Skutečné sebevědomí přichází zevnitř, ne z vnějších zdrojů.",
        "irony": "😏 Snažíš se zapadnout, ale ve skutečnosti jsi už teď jedinečný.",
        "sarcasm": "🙄 Jo, protože závislost na názorech ostatních je vždycky lepší než mít vlastní názor a stát si za ním.",
        "essence": "Skutečné sebevědomí a svoboda přichází z vlastního přijetí a autenticity, závislost na názorech ostatních nás svazuje.",
        "story": "Loutka na tisíci provázků. \"Co si pomyslí?\" Moje první a poslední myšlenka. Oblékám se pro druhé. Mluvím pro druhé. Žiju pro druhé. Jsem, co si myslí, že jsem. Měním se podle publika. Pro každého jiná verze. Jsem chameleón bez vlastní barvy. Zrcadlo, které jen odráží. Pak přijde situace, kdy nemohu zavděčit všem. Musím volit. A v té volbě objevuji něco, co jsem ztratil - sebe. Začínám poslouchat vnitřní hlas. Tichý. Nejistý. Ale můj. Někteří jsou zklamaní. Někteří odchází. Ale ti praví zůstávají. Závislost na názorech je vězení, které si stavíme sami. Když následuji vnitřní kompas, možná nebudu populární, ale budu autentický. Energie přizpůsobování se mění v energii autenticity. A autenticita přitahuje ty správné lidi.",
        "storySummary": "Příběh ukazuje, jak následování vnitřního hlasu a autenticita přináší svobodu a přitahuje ty správné lidi."
    },
    {
        "number": 43,
        "title": "Strach z neúspěchu vs. Odvaha k pokusu",
        "frequency": "Frekvence 'Co Když To Nepůjde'",
        "core": "🦁 Odvaha je klíčem k překonání strachu z neúspěchu.",
        "experience": "🏆 Dnes se pokus o něco, co tě děsí, ale zároveň vzrušuje.",
        "oxymoron": "🔄 Neúspěch je jen krok na cestě k úspěchu",
        "canon": "📖 Kdo se nebojí neúspěchu, ten se nebojí ani úspěchu.",
        "catharsis": "🌈 Úleva z puštění strachu z neúspěchu",
        "reality": "⏳ Každý pokus tě přibližuje k úspěchu.",
        "irony": "😅 Bojíš se neúspěchu, ale ve skutečnosti je neúspěch tvým nejlepším učitelem.",
        "sarcasm": "🙃 Jo, protože bát se neúspěchu a nikdy to nezkusit je vždycky nejlepší volba.",
        "essence": "Odvaha zkusit nové věci a přijímat chyby jako učitele vede k růstu, svobodě a vnitřnímu klidu, strach z neúspěchu nás paralyzuje.",
        "story": "Start, který stále odkládám. \"Co když to nevyjde?\" Strach mě paralyzuje. Raději sním o úspěchu, než riskuji neúspěch. Jsem mistr plánování, který nikdy nezačne. Čekám na perfektní moment. Perfektní podmínky. Perfektní jistotu. Ale perfektní nikdy nepřijde. A já stárnu s nesplněnými sny. Pak potkám podnikatele. Zkrachoval třikrát. \"Jak to zvládáš?\" ptám se. \"Každý neúspěch mě naučil něco, co vedlo k úspěchu. Bez těch pádů bych nikdy nevzlétl.\" Začínám. Nedokonale. Nejistě. Ale začínám. První pokus - neúspěch. Ale svět se nezhroutil. Naopak - něco jsem se naučil. Strach z neúspěchu je strach z učení. Když přijmu neúspěch jako učitele, ne nepřítele, všechno se změní. Energie strachu se mění v energii zvědavosti. A zvědavost vede k objevům - i k objevení vlastních schopností.",
        "storySummary": "Příběh ukazuje, jak každý pokus a přijetí neúspěchu jako učitele vede k růstu a objevení vlastních schopností."
    },
    {
        "number": 44,
        "title": "Nedostatek sebedůvěry vs. Sebevědomí",
        "frequency": "Frekvence 'Nevěřím Si'",
        "core": "🌟 Sebevědomí je víra v sebe a své schopnosti.",
        "experience": "💪 Dnes si věř a neboj se projevit své schopnosti.",
        "oxymoron": "🔄 Nedostatek sebedůvěry je přebytek strachu",
        "canon": "📖 Kdo si věří, ten dokáže.",
        "catharsis": "🔥 Úleva z puštění strachu a pochybností o sobě",
        "reality": "⏳ Sebevědomí roste s každým úspěchem a překonanou překážkou.",
        "irony": "😅 Bojíš se projevit, ale ve skutečnosti je tvá odvaha tím, co tě posune vpřed.",
        "sarcasm": "🙃 Jo, protože bát se projevit a nikdy to nezkusit je vždycky nejlepší volba.",
        "essence": "Sebevědomí roste s každým úspěchem a odvahou zkusit něco nového, nedostatek sebedůvěry nás brzdí.",
        "story": "Obr, který si myslí, že je trpaslík. \"Nejsem dost dobrý.\" Moje denní mantra. Porovnávám své začátky s vrcholy druhých. Vidím své slabosti, jejich síly. Jsem věčně nedostatečný. Schovávám se. Mlčím na poradách. Odmítám příležitosti. \"To není pro mě.\" Ale uvnitř touha křičí. Pak dostanu nečekanou pochvalu. \"Jsi expert,\" říká kolega. \"Expert? Já?\" Vidí něco, co nevidím. Možná je čas sundat si klapky. Začínám si všímat malých úspěchů. Dokončený úkol - výhra. Překonaný strach - triumf. Stavím sebevědomí po kapkách, ne litrech. Sebevědomí není arogance. Je to realistický pohled na vlastní schopnosti. Když přestanu porovnávat a začnu růst, energie sebepodceňování se mění v energii seberozvoje. A růst? Ten vytváří skutečné, nezlomné sebevědomí.",
        "storySummary": "Příběh ukazuje, jak malé úspěchy a odvaha překonávat strach budují skutečné sebevědomí."
    },
    {
        "number": 45,
        "title": "Nedostatek motivace vs. Vnitřní motivace",
        "frequency": "Frekvence 'Nemám Žádnou Chuť'",
        "core": "🔥 Vnitřní motivace je klíčem k dosažení cílů.",
        "experience": "🎯 Dnes najdi vnitřní motivaci k dosažení svých cílů.",
        "oxymoron": "🔄 Nedostatek motivace je přebytek vnějších očekávání",
        "canon": "📖 Kdo je motivován zevnitř, ten dosáhne všeho, co si zamane.",
        "catharsis": "🌈 Úleva z puštění vnějších tlaků a očekávání",
        "reality": "⏳ Skutečná motivace přichází zevnitř, když děláš to, co miluješ.",
        "irony": "😅 Snažíš se najít motivaci venku, ale ve skutečnosti je všechno, co potřebuješ, uvnitř tebe.",
        "sarcasm": "🙃 Jo, protože postrádat motivaci a nikdy nic nedělat je vždycky lepší než být motivovaný a aktivní.",
        "essence": "Vnitřní motivace a smysl jsou klíčem k vytrvalosti a síle, vnější tlaky vedou k apatii.",
        "story": "Motor, který nechce nastartovat. \"Nemám chuť.\" Na nic. Vstát je boj. Pracovat muka. Žít povinnost. Jsem auto bez paliva, které tlačí ostatní. Hledám motivaci venku. Motivační videa. Citáty. Rady. Ale efekt vydrží hodinu. Pak zase prázdno. Jsem závislý na vnější energii. Pak přijde moment. Vidím někoho pomáhat. Nic velkého. Ale jejich oči září. \"Proč to děláš?\" ptám se. \"Protože chci. Protože to dává smysl.\" Začínám hledat své \"proč\". Ne co musím, ale co chci. Ne co se očekává, ale co mě pálí. A pomalu, jako úsvit, přichází. Motivace zvenku je jako vítr - přijde a odejde. Motivace zevnitř je jako oheň - když ho rozdmýcháš, hoří sám. Energie apatie se mění v energii smyslu. A smysl? Ten je nejsilnější motor.",
        "storySummary": "Příběh ukazuje, jak nalezení vlastního 'proč' a vnitřní motivace proměňuje apatii v energii a vytrvalost."
    },
    {
        "number": 46,
        "title": "Strach z intimity vs. Odvaha k blízkosti",
        "frequency": "Frekvence 'Nikdy Se Nikomu Nepřiblížím'",
        "core": "❤️ Odvaha k intimite je klíčem k hlubokým vztahům.",
        "experience": "🤝 Dnes se otevři blízkosti s někým, koho máš rád.",
        "oxymoron": "🔄 Strach z intimity je touha po lásce v zajetí strachu",
        "canon": "📖 Kdo se nebojí blízkosti, ten zažije pravou lásku.",
        "catharsis": "🌊 Úleva z puštění strachu z intimity",
        "reality": "🌍 Intimita přináší hluboké uspokojení a radost.",
        "irony": "😅 Bojíš se intimity, ale ve skutečnosti je intimita tím, co tě osvobodí.",
        "sarcasm": "🙃 Jo, protože bát se intimity a nikdy se nikomu nepřiblížit je vždycky nejlepší volba.",
        "essence": "Opravdová blízkost a naplnění vzniká až s odvahou být zranitelný a otevřít se druhým.",
        "story": "Zeď, kterou stavím kolem srdce. \"Nechci být zraněný.\" Tak držím odstup. Miluju, ale s výhradami. Otvírám se, ale ne úplně. Jsem blízko, ale nikdy dost blízko. Vztahy jsou povrchní. Bezpečné. Prázdné. Toužím po hlubším spojení, ale strach je silnější. Co když mě opustí? Zradí? Zraní? Pak přijde někdo trpělivý. Nenaléhá. Čeká. A pomalu, cihlu po cihle, bourám zeď. Je to děsivé. Jsem zranitelný. Nahý. Ale v té zranitelnosti nacházím sílu. Intimita není slabost - je to odvaha být viděn. Celý. Skutečný. S jizvami i krásou. Strach z intimity je strach ze sebe sama. Když přijmu sebe, mohu přijmout i blízkost druhého. Energie obrany se mění v energii otevřenosti. A v otevřenosti vzniká něco vzácného - opravdové spojení dvou duší.",
        "storySummary": "Příběh ukazuje, jak bourání vnitřních zdí a přijetí vlastní zranitelnosti vede k hlubokému spojení a svobodě v lásce."
    },
    {
        "number": 47,
        "title": "Idealizace vs. Realita",
        "frequency": "Frekvence 'Všechno Bylo Lepší Dřív'",
        "core": "🔍 Realita je často jiná, než si ji malujeme.",
        "experience": "🖼️ Dnes se podívej na něco, co idealizuješ, a uvidíš jeho skutečnou podobu.",
        "oxymoron": "🔄 Idealizace je slepota, realita je osvícení",
        "canon": "📖 Kdo vidí věci takové, jaké jsou, ten je svobodný.",
        "catharsis": "🌈 Úleva z puštění idealizovaných představ",
        "reality": "🪞 Skutečnost je často mnohem bohatší a zajímavější než jakákoli idealizace.",
        "irony": "😏 Idealizuješ minulost, ale zapomínáš na důvody, proč jsi odešel.",
        "sarcasm": "🙄 Jo, protože vidět věci realisticky je vždycky horší než je idealizovat.",
        "essence": "Přijetí reality takové, jaká je, přináší svobodu a možnost skutečně žít. Idealizace nás odvádí od přítomnosti.",
        "story": "Růžové brýle minulosti. \"Všechno bylo lepší dřív.\" Expartner byl dokonalý (zapomínám na hádky). Stará práce úžasná (zapomínám na stres). Minulost je ráj, přítomnost peklo. Žiju v muzeu vzpomínek. Leštím je, upravuju, idealizuju. Současnost nemá šanci. Je vždy horší než upravená minulost. Pak najdu starý deník. Čtu své zápisy z \"dokonalé\" doby. Šok. Stěžoval jsem si. Byl jsem nešťastný. Toužil jsem po změně. Realita byla jiná než vzpomínka. Začínám vidět jasněji. Minulost nebyla lepší ani horší. Byla jiná. Jako současnost. Jako budoucnost. Každá doba má své světlo i stín. Sundávám růžové brýle. Bolí to. Ale v té bolesti je svoboda. Když přijmu realitu takovou, jaká je, můžu s ní pracovat. Energie nostalgie se mění v energii přítomnosti. A přítomnost? Ta je jediné místo, kde můžu žít.",
        "storySummary": "Příběh ukazuje, jak sundání růžových brýlí a přijetí skutečnosti umožňuje žít naplno v přítomnosti a nalézt v ní hodnotu."
    },
    {
        "number": 48,
        "title": "Povrchní úspěch vs. Skutečný úspěch",
        "frequency": "Frekvence 'Úspěch Se Mě Netýká'",
        "core": "🏆 Skutečný úspěch je vnitřní pocit naplnění, ne vnější uznání.",
        "experience": "🌈 Dnes si definuj úspěch po svém, nezávisle na názorech ostatních.",
        "oxymoron": "🔄 Úspěch je cesta, ne cíl. Cíl je jen iluze úspěchu",
        "canon": "📖 Kdo hledá úspěch venku, nenajde ho nikdy.",
        "catharsis": "🌊 Úleva z puštění potřebnosti být úspěšný podle společnosti",
        "reality": "🪞 Skutečný úspěch přichází zevnitř, když následuješ svou pravou cestu.",
        "irony": "😏 Snažíš se být úspěšný podle ostatních, ale zapomínáš na to, co tě skutečně činí šťastným.",
        "sarcasm": "🙄 Jo, protože být úspěšný podle společnosti je vždycky lepší než být šťastný a spokojený sám se sebou.",
        "essence": "Povrchní úspěch je o vnějším uznání, skutečný úspěch je o vnitřním naplnění a smyslu.",
        "story": "Trofeje, které neznamenají nic. Sbírám úspěchy jako známky. Povýšení - mám. Drahé auto - mám. Obdiv kolegů - mám. Ale proč se cítím tak prázdný? \"Úspěch se mě netýká,\" říkám, ale lžu. Honím ho každý den. Jen ho honím špatným směrem. Venku místo uvnitř. Pak potkám učitelku. Malý plat. Žádná sláva. Ale oči jí září. \"Dnes se Tomáš naučil číst!\" říká s nadšením milionáře. Začínám předefinovávat úspěch. Ne co vidí ostatní, ale co cítím já. Ne kolik mám, ale kolik dávám. Ne kam jsem došel, ale kudy jdu. Skutečný úspěch je vnitřní záležitost. Když dělám, co mě naplňuje, vnější úspěch možná přijde, možná ne. Ale už na něm nezáleží. Energie honění prázdných trofejí se mění v energii smysluplné práce. A smysl? Ten je největší úspěch.",
        "storySummary": "Příběh ukazuje, jak předefinování úspěchu podle vlastních hodnot přináší radost, smysl a vnitřní naplnění bez ohledu na vnější uznání."
    },
    {
        "number": 49,
        "title": "Strach z osamělosti vs. Radost z osamělosti",
        "frequency": "Frekvence 'Být Sám Je Nejhorší'",
        "core": "🌅 Osamělost může být cestou k sebepoznání a vnitřnímu klidu.",
        "experience": "🧘 Dnes si užij chvíle osamělosti jako příležitost k růstu.",
        "oxymoron": "🔄 Osamělost je plná společnosti, společnost je plná osamělosti",
        "canon": "📖 Kdo umí být sám, ten je svobodný.",
        "catharsis": "🌊 Úleva z puštění strachu z osamělosti",
        "reality": "🌍 Osamělost je přirozenou součástí života, kterou je třeba přijmout.",
        "irony": "😅 Bojíš se osamělosti, ale ve skutečnosti je osamělost tvým nejlepším učitelem.",
        "sarcasm": "🙃 Jo, protože bát se osamělosti a nikdy si neužít svůj vlastní společnost je vždycky nejlepší volba.",
        "essence": "V samotě lze objevit vnitřní klid, svobodu a hlubší poznání sebe sama. Strach z osamělosti je přirozený, ale překonatelný.",
        "story": "Ticho, které křičí. \"Nesnáším být sám.\" Zapínám televizi. Scrolluju telefon. Hledám společnost. Cokoli, jen ne ticho. V tichu slyším věci, které nechci slyšet. Osamělost je nepřítel. Bojuju s ní každý den. Prázdné vztahy jsou lepší než žádné. Hluk je lepší než ticho. Nebo ne? Pak musím být sám. Nucená karanténa. První dny peklo. Ale pak... něco se mění. V tichu začínám slyšet sám sebe. Poprvé za roky. Objevuji rozdíl - osamělost a samota. Osamělost je prázdnota. Samota je plnost. Když jsem sám se sebou v míru, nejsem nikdy sám. Učím se být svou vlastní společností. Energie úniku se mění v energii sebepoznání. A když umím být sám, moje vztahy s druhými jsou kvalitnější. Nejsem s nimi z nouze, ale z volby.",
        "storySummary": "Příběh ukazuje, jak přijetí ticha a samoty vede k sebepoznání, vnitřnímu míru a kvalitnějším vztahům s ostatními."
    },
    {
        "number": 50,
        "title": "Závislost na minulosti vs. Žití přítomností",
        "frequency": "Frekvence 'Minulost Určuje Můj Život'",
        "core": "⏳ Přítomnost je dar, minulost je lekce.",
        "experience": "🎁 Dnes se soustřeď na přítomný okamžik a na to, co ti přináší.",
        "oxymoron": "🔄 Minulost je budoucnost v jiném čase",
        "canon": "📖 Kdo žije v přítomnosti, ten je svobodný.",
        "catharsis": "🌊 Úleva z puštění pout minulosti",
        "reality": "🌈 Každý okamžik je novou příležitostí k růstu a změně.",
        "irony": "😏 Držíš se minulosti, ale ve skutečnosti je budoucnost plná naděje.",
        "sarcasm": "🙄 Jo, protože žít v minulosti a litovat se je vždycky lepší než žít přítomností a těšit se na budoucnost.",
        "essence": "Skutečná svoboda a růst přichází s plným prožíváním přítomnosti, minulost je učitel, ne vězení.",
        "story": "Řetězy včerejška. Žiju ve včerejšku. Co jsem měl udělat jinak. Co jsem měl říct. Kde jsem selhal. Minulost je film, který pouštím dokola. \"Kdyby...\" Moje oblíbená hra. Kdyby tehdy. Kdyby tamto. Přepisuju scénáře, které už dávno skončily. Jsem dramaturg svého života - bohužel zpětně. Pak přijde moment, který mě probudí. Dítě se ptá: \"Tati, hraješ si se mnou?\" Držím hračku, ale myslí jsem jinde. Promarnuji přítomnost kvůli minulosti. Začínám cvičit přítomnost. Když mysl utíká dozadu, vracím ji. Sem. Teď. Do této chvíle. Jediné, která je skutečná. Minulost je učitel, ne vězení. Když se naučím lekci, můžu ji pustit. Energie litování se mění v energii přítomnosti. A v přítomnosti objevuji zázrak - život se děje teď, ne včera.",
        "storySummary": "Příběh ukazuje, jak puštění minulosti a návrat do přítomného okamžiku přináší zázrak života a možnost opravdové změny."
    },
    {
        "number": 51,
        "title": "Strach z budoucnosti vs. Víra v budoucnost",
        "frequency": "Frekvence 'Co Když Se Stane Něco Špatného'",
        "core": "🌈 Víra v lepší zítřky nás posiluje.",
        "experience": "🌅 Dnes měj víru v pozitivní vývoj událostí.",
        "oxymoron": "🔄 Strach z budoucnosti je naděje v zajetí strachu",
        "canon": "📖 Kdo věří v budoucnost, ten ji může změnit.",
        "catharsis": "🔥 Úleva z puštění strachu z budoucnosti",
        "reality": "⏳ Budoucnost je otevřená, plná možností a příležitostí.",
        "irony": "😅 Bojíš se budoucnosti, ale ve skutečnosti je budoucnost tím, co si z ní uděláš.",
        "sarcasm": "🙃 Jo, protože bát se budoucnosti a nikdy nic nezměnit je vždycky lepší než mít víru v budoucnost a něco pro ni udělat.",
        "essence": "Víra v pozitivní vývoj a otevřenost možnostem dává sílu a naději, strach z budoucnosti nás paralyzuje.",
        "story": "Katastrofické scénáře. \"Co když...?\" Můj mozek je hollywoodské studio katastrofických filmů. Nemoc. Chudoba. Opuštěnost. Promítám si nejhorší scénáře dokola. Strach z budoucnosti mě paralyzuje. Raději nic neměním, abych nic neriskoval. Ale v tom \"nic\" pomalu umírám. Pak přijde to, čeho jsem se bál. A překvapení - zvládnu to. Nejsem připravený, ale adaptuji se. Jsem silnější, než jsem si myslel. Začínám důvěřovat. Ne že všechno dopadne dobře, ale že to zvládnu. Ať přijde cokoli. Život mě připravil už tolikrát. Budoucnost není nepřítel, kterého musím porazit. Je to cesta, kterou jdu krok po kroku. Energie strachu se mění v energii přípravy. Připravuju se, jak můžu, a pak důvěřuju. A v té důvěře nacházím klid.",
        "storySummary": "Příběh ukazuje, jak důvěra ve vlastní schopnosti a otevřenost novým možnostem proměňuje strach v klid a chuť tvořit."
    },
    {
        "number": 52,
        "title": "Přetížení informacemi vs. Otevřenost k učení",
        "frequency": "Frekvence 'Je To Příliš Složitá'",
        "core": "📚 Otevřenost k novým informacím a zkušenostem nás obohacuje.",
        "experience": "🧠 Dnes se otevři novým myšlenkám a názorům.",
        "oxymoron": "🔄 Přetížení informacemi je nedostatek víry v sebe",
        "canon": "📖 Kdo se nebojí učit, ten roste.",
        "catharsis": "🌊 Úleva z puštění pocitu přetížení informacemi",
        "reality": "🌍 Svět je plný znalostí a moudrosti, stačí je jen hledat a přijímat.",
        "irony": "😏 Bojíš se, že se utopíš v informacích, ale ve skutečnosti je to právě víra v sebe, co tě zachrání.",
        "sarcasm": "🙄 Jo, protože bát se informací a nikdy se nic nenaučit je vždycky lepší než být otevřený a učit se novým věcem.",
        "essence": "Otevřenost k učení a schopnost filtrovat podstatné přináší klid, moudrost a jasnost, přetížení informacemi nás paralyzuje.",
        "story": "Tonoucí v moři dat. Informace, informace, informace. Čtu všechno. Sleduju všechno. Vstřebávám všechno. Ale čím více vím, tím míň rozumím. Jsem walking Google bez moudrosti. \"Je to příliš složité.\" Svět je chaos dat. Analýza paralýza. Vím milion faktů, ale neumím žít. Informace mě dusí místo osvobozují. Pak potkám moudrého starce. Má jednu knihu. \"Stačí?\" ptám se. \"Víc než,\" směje se. \"Moudrost není v množství, ale v hloubce.\" Začínám filtrovat. Méně, ale lépe. Hloubka místo šířky. Pochopení místo memorování. Kvalita místo kvantity. Objevuji paradox - čím méně informací, tím větší jasnost. Moudrost není v tom vědět všechno, ale vědět, co je důležité. Energie přetížení se mění v energii soustředění. A v soustředění nacházím to, co hledám - pochopení.",
        "storySummary": "Příběh ukazuje, jak zaměření na kvalitu a hloubku místo kvantity informací vede k pochopení a vnitřnímu klidu."
    },
    {
        "number": 53,
        "title": "Nedostatek sebereflexe vs. Sebereflexe",
        "frequency": "Frekvence 'Nikdy Se Nezamýšlím'",
        "core": "🔍 Sebereflexe je klíčem k osobnímu růstu a pochopení sebe sama.",
        "experience": "🪞 Dnes si najdi čas na zamyšlení nad svým životem a činy.",
        "oxymoron": "🔄 Nedostatek sebereflexe je sebereflexe v nevědomosti",
        "canon": "📖 Kdo se zamýšlí, ten roste.",
        "catharsis": "🌊 Úleva z puštění povrchního pohledu na sebe a svůj život",
        "reality": "⏳ Skutečný růst přichází s hlubokým pochopením sebe sama.",
        "irony": "😅 Myslíš, že víš, kdo jsi, ale ve skutečnosti je to právě sebereflexe, co ti ukáže cestu.",
        "sarcasm": "🙃 Jo, protože ignorování sebe sama a svých pocitů je vždycky lepší než se zamyslet a růst.",
        "essence": "Odvaha k sebereflexi otevírá cestu k růstu a vědomému životu, nedostatek sebereflexe nás drží na povrchu.",
        "story": "Cizinec v zrcadle. \"Nikdy se nezamýšlím.\" Žiju na povrchu. Akce, reakce, žádná reflexe. Jsem robot na autopilota. Dělám, ale nevím proč. Sebereflexe je ztráta času. Mám důležitější věci. Práci. Zábavu. Cokoli kromě zastavení a zamyšlení. Kdo jsem? Příliš velká otázka. Pak přijde krize. Musím se zastavit. V tichu nucené pauzy potkávám cizince - sebe. Kdo je ten člověk v zrcadle? Co chce? Kam jde? Začínám si povídat sám se sebou. Zpočátku rozpačitě. Pak zvědavě. Objevuju vrstvy, o kterých jsem nevěděl. Motivy. Strachy. Touhy. Sebereflexe není narcismus. Je to údržba duše. Když rozumím sobě, rozumím i druhým. Energie bezmyšlenkovitého jednání se mění v energii vědomého života. A vědomý život? Ten stojí za to žít.",
        "storySummary": "Příběh ukazuje, jak zastavení a upřímný pohled do vlastního nitra vede k pochopení, růstu a kvalitnějším vztahům."
    },
    {
        "number": 54,
        "title": "Strach z pravdy vs. Odvaha k pravdě",
        "frequency": "Frekvence 'Raději Nevím'",
        "core": "🛡️ Odvaha čelit pravdě nás osvobozuje.",
        "experience": "🕊️ Dnes čel pravdě, i když je bolestivá.",
        "oxymoron": "🔄 Strach z pravdy je otroctví, odvaha k pravdě je svoboda",
        "canon": "📖 Kdo se nebojí pravdy, ten je svobodný.",
        "catharsis": "🔥 Úleva z puštění strachu z pravdy",
        "reality": "🌈 Pravda je osvobozující, i když je někdy bolestivá.",
        "irony": "😏 Bojíš se pravdy, ale ve skutečnosti je pravda tím, co tě osvobodí.",
        "sarcasm": "🙄 Jo, protože bát se pravdy a žít v lži je vždycky lepší než čelit pravdě a být svobodný.",
        "essence": "Odvaha čelit pravdě přináší lehkost, autenticitu a svobodu, strach z pravdy nás drží v zajetí iluzí.",
        "story": "Lži, které říkám sám sobě. \"Raději nevědět.\" Zavírám oči. Ignoruju signály. Pravda bolí, tak volím lež. Pohodlnou. Bezpečnou. Smrtící. Žiju v bublině iluzí. Vztah je perfektní (ignoruju nevěru). Práce skvělá (ignoruju vyhoření). Zdraví v pořádku (ignoruju příznaky). Pak bublina praskne. Pravda mě zasáhne jako tsunami. Bolí víc, protože jsem ji tak dlouho popíral. Ale po bolesti... úleva? Začínám čelit pravdě po kouscích. Malé pravdy vedou k větším. Každá bolí, ale také osvobozuje. Lži byly těžké břemeno. Pravda neničí - očišťuje. Když vím, kde jsem, můžu jít, kam chci. Energie udržování lží se mění v energii autentického života. A v autenticitě nacházím něco nečekaného - lehkost bytí.",
        "storySummary": "Příběh ukazuje, jak postupné přijímání pravdy, i když bolí, vede k úlevě, svobodě a lehkosti bytí."
    },
    {
        "number": 55,
        "title": "Závislost na úspěchu vs. Vnitřní uspokojení",
        "frequency": "Frekvence 'Musím Být Úspěšný'",
        "core": "🏆 Skutečný úspěch je vnitřní pocit naplnění, ne vnější uznání.",
        "experience": "🌈 Dnes si definuj úspěch po svém, nezávisle na názorech ostatních.",
        "oxymoron": "🔄 Úspěch je cesta, ne cíl. Cíl je jen iluze úspěchu",
        "canon": "📖 Kdo hledá úspěch venku, nenajde ho nikdy.",
        "catharsis": "🌊 Úleva z puštění potřebnosti být úspěšný podle společnosti",
        "reality": "🪞 Skutečný úspěch přichází zevnitř, když následuješ svou pravou cestu.",
        "irony": "😏 Snažíš se být úspěšný podle ostatních, ale zapomínáš na to, co tě skutečně činí šťastným.",
        "sarcasm": "🙄 Jo, protože být úspěšný podle společnosti je vždycky lepší než být šťastný a spokojený sám se sebou.",
        "essence": "Skutečné naplnění přichází, když najdeme vnitřní klid a definujeme úspěch podle sebe, závislost na úspěchu nás žene do nekonečného závodu.",
        "story": "Závod, který nikdy nekončí. Běžím. Rychleji. Výš. Víc. Úspěch je vždy o krok dál. Dosáhnu cíle, posunu metu. Jsem hamster v kolečku vlastních ambicí. \"Musím být úspěšný.\" Ale pro koho? Proč? Kdy bude dost? Otázky přehluším dalším během. Další metou. Dalším cílem. Pak se zhroutím. Tělo řekne dost. V nemocniční posteli, nucený klid. A v tom klidu něco slyším - ticho. Poprvé za roky. Začínám hledat úspěch uvnitř. Ne v číslech. V pocitech. Klid je úspěch. Spokojenost je úspěch. Přítomnost je úspěch. Pochopil jsem - vnější úspěch bez vnitřního klidu je prázdné vítězství. Energie honby se mění v energii bytí. A v bytí nacházím to, co jsem celou dobu hledal venku - naplnění.",
        "storySummary": "Příběh ukazuje, jak zastavení a hledání vnitřního klidu proměňuje honbu za úspěchem v pocit naplnění a spokojenosti."
    },
    {
        "number": 56,
        "title": "Strach z odmítnutí vs. Sebevědomí v odmítnutí",
        "frequency": "Frekvence 'Co Když Mě Odradí'",
        "core": "🛡️ Sebevědomí tě chrání před strachem z odmítnutí.",
        "experience": "💪 Dnes se postav svému strachu z odmítnutí a překonej ho.",
        "oxymoron": "🔄 Odmítnutí je příležitost k růstu, strach z odmítnutí je jeho překážkou",
        "canon": "📖 Kdo se nebojí odmítnutí, ten roste.",
        "catharsis": "🔥 Úleva z puštění strachu z odmítnutí",
        "reality": "🌱 Každé odmítnutí je krokem k něčemu lepšímu.",
        "irony": "😅 Bojíš se odmítnutí, ale ve skutečnosti tě odmítnutí posiluje.",
        "sarcasm": "🙃 Jo, protože bát se odmítnutí a nikdy neriskovat je vždycky nejlepší volba.",
        "essence": "Každé odmítnutí je příležitostí k růstu a posílení sebevědomí, strach z odmítnutí nás paralyzuje.",
        "story": "Ne, které buduje. \"Co když řeknou ne?\" Paralýza. Raději mlčím. Nežádám. Neprosím. Život je série promeškaných příležitostí kvůli strachu z dvou písmen. Odmítnutí rovná se selhání. Rovná se nejsem dost dobrý. Každé ne je rána do sebevědomí. Tak raději zůstávám v bezpečí své ulity. Pak musím požádat. O pomoc. Zranitelný. Vystavený. \"Ne,\" zní odpověď. Ale... svět se nezhroutil? Já se nezhroutil? Začínám sbírat \"ne\". Každé je lekce. Každé mě posouvá blíž k \"ano\". Odmítnutí není o mně - je o souladu. Timing. Potřebách. Zranitelnost není slabost. Je to největší odvaha. Když riskuju odmítnutí, otevírám se přijetí. Energie strachu se mění v energii odvahy. A odvaha? Ta přitahuje správné \"ano\".",
        "storySummary": "Příběh ukazuje, jak sbírání zkušeností s odmítnutím vede k odvaze, větší otevřenosti a přijetí sebe sama."
    },
    {
        "number": 57,
        "title": "Nedostatek času vs. Dostatek času",
        "frequency": "Frekvence 'Nikdy Nemám Čas'",
        "core": "⏳ Čas je relativní, jeho nedostatek je iluze.",
        "experience": "🕰️ Dnes si najdi čas na to, co je pro tebe skutečně důležité.",
        "oxymoron": "🔄 Nedostatek času je přebytek času v jiném kabátu",
        "canon": "📖 Kdo si váží času, ten má času dost.",
        "catharsis": "🌊 Úleva z puštění pocitu nedostatku času",
        "reality": "🌍 Čas je tvůj spojenec, ne nepřítel.",
        "irony": "😏 Stěžuješ si na nedostatek času, ale ve skutečnosti jen špatně hospodaříš se svým časem.",
        "sarcasm": "🙄 Jo, protože nikdy nemít čas je vždycky lepší než mít čas a nevyužít ho.",
        "essence": "Skutečný dostatek času vzniká, když jsme přítomní a vědomě hospodaříme se svým časem, nedostatek času je často iluze.",
        "story": "Zlodej jménem spěch. \"Nemám čas!\" Křičím na hodiny. Běžím od úkolu k úkolu. Multitasking. Efektivita. Produktivita. Ale čím rychleji běžím, tím míň stíhám. Čas je nepřítel. Krade mi život. Je ho málo. Uniká. Musím ho chytit. Spoutat. Ovládnout. Ale čas se směje mým pokusům. Pak se musím zastavit. Dopravní zácpa. Hodina neplánovaného klidu. Panika se mění v... úlevu? V klidu čas plyne jinak. Začínám experimentovat. Dělám jednu věc. Plně. Soustředěně. Paradox - trvá to kratší dobu. A užívám si to. Čas není množství, ale kvalita. Když spěchám, čas uniká. Když jsem přítomný, čas se roztahuje. Energie spěchu se mění v energii přítomnosti. A v přítomnosti je vždycky dost času.",
        "storySummary": "Příběh ukazuje, jak zpomalení a vědomé prožívání přítomnosti proměňuje pocit nedostatku času v dostatek a klid."
    },
    {
        "number": 58,
        "title": "Přetížení vs. Pohodlí",
        "frequency": "Frekvence 'Mám Příliš Mnoho Povinností'",
        "core": "⚖️ Rovnováha mezi povinnostmi a odpočinkem je klíčem k pohodě.",
        "experience": "🧘 Dnes si naplánuj čas na odpočinek a regeneraci.",
        "oxymoron": "🔄 Přetížení je pohodlí v extrému",
        "canon": "📖 Kdo se nebojí odpočinku, ten je silný.",
        "catharsis": "🌊 Úleva z puštění pocitu přetížení",
        "reality": "⏳ Odpočinek není lenost, je to nutnost.",
        "irony": "😅 Snažíš se být produktivní, ale zapomínáš na důležitost odpočinku.",
        "sarcasm": "🙃 Jo, protože být přetížený a ve stresu je vždycky lepší než být v pohodě a vyrovnaný.",
        "essence": "Rovnováha mezi prací a odpočinkem přináší dlouhodobou pohodu a radost, přetížení je důsledkem zanedbání odpočinku.",
        "story": "Svíčka hořící z obou konců. Makám. Od rána do noci. Sedm dní v týdnu. Jsem stroj na produktivitu. Odpočinek je pro slabé. Spánek pro líné. Až dokud... \"Nemůžu.\" Tělo odmítá. Mysl mlží. Duše křičí. Vyhoření. Svíčka dohořela. Ze stroje zbyla hromada šrotu. V popelu vyhoření hledám odpovědi. Kde jsem udělal chybu? Našel jsem ji - myslel jsem, že jsem nekonečný zdroj. Učím se rytmus. Práce a odpočinek. Napětí a uvolnění. Inspirace a expirace. Život má rytmus. Když ho respektuju, prosperuju. Udržitelnost není slabost. Je to moudrost. Energie vyhoření se mění v energii rovnováhy. A v rovnováze nacházím něco, co jsem ztratil - radost z práce.",
        "storySummary": "Příběh ukazuje, jak respektování rytmu práce a odpočinku vede k udržitelnosti, radosti a prevenci vyhoření."
    },
    {
        "number": 59,
        "title": "Nespokojenost vs. Spokojenost",
        "frequency": "Frekvence 'Nikdy Nejsem Spokojený'",
        "core": "😊 Spokojenost je stav mysli, ne okolností.",
        "experience": "🌼 Dnes najdi důvod k spokojenosti v maličkostech.",
        "oxymoron": "🔄 Nespokojenost je spokojenost v obráceném pořadí",
        "canon": "📖 Kdo je spokojený s málem, tomu bude dáno hodně.",
        "catharsis": "🌊 Úleva z puštění pocitu nespokojenosti",
        "reality": "🌈 Štěstí a spokojenost přicházejí z uvnitř, ne z vnějších okolností.",
        "irony": "😅 Hledáš spokojenost venku, ale ve skutečnosti je uvnitř tebe.",
        "sarcasm": "🙄 Jo, protože být nespokojený a neustále si stěžovat je vždycky lepší než být spokojený a šťastný.",
        "essence": "Skutečná spokojenost vzniká z vděčnosti a zaměření na to, co už máme, nespokojenost pramení z neustálého hledání venku.",
        "story": "Věčně prázdná sklenice. \"Není to dost.\" Moje sklenice je vždy poloprázdná. Partner mohl být lepší. Práce zajímavější. Život vzrušující. Jsem černá díra nespokojenosti. Stěžuju si. Je to můj koníček. Sport. Profese. Najdu chybu v ráji. Problém v dokonalosti. Jsem mistr negativity. Pak potkám člověka v hospicu. Umírá. A děkuje. Za ranní slunce. Za chuť vody. Za poslední dech. Stydím se. Začínám cvičit vděčnost. Násilně. Neupřímně. Ale pomalu se něco mění. Začínám vidět. Opravdu vidět. Zázraky všude. Vděčnost není popření problémů. Je to změna fokusu. Energie stěžování se mění v energii oceňování. A svět? Ten se nemění. Měním se já. A s mým pohledem se mění i můj svět.",
        "storySummary": "Příběh ukazuje, jak vděčnost a změna pohledu proměňují nespokojenost v pocit naplnění a štěstí."
    },
    {
        "number": 60,
        "title": "Ztráta vs. Zisk",
        "frequency": "Frekvence 'Mám Strach, Že Ztratím'",
        "core": "📉 Ztráta je příležitostí k novému začátku.",
        "experience": "🌱 Dnes se zaměř na to, co můžeš získat, místo toho, co můžeš ztratit.",
        "oxymoron": "🔄 Zisk je ztráta v přestrojení",
        "canon": "📖 Kdo se nebojí ztráty, ten získá.",
        "catharsis": "🔥 Úleva z puštění strachu ze ztráty",
        "reality": "🌍 Každý konec je novým začátkem, stačí se na to dívat z jiné perspektivy.",
        "irony": "😏 Bojíš se ztráty, ale ve skutečnosti je ztráta často požehnáním v přestrojení.",
        "sarcasm": "🙃 Jo, protože bát se ztráty a nikdy neriskovat je vždycky nejlepší volba.",
        "essence": "Odevzdání a důvěra otevírají cestu k růstu a svobodě, ztráta není konec, ale pozvání k novému začátku.",
        "story": "Sevřená pěst. Držím. Křečovitě. Zoufale. Lidi. Věci. Vzpomínky. Strach ze ztráty mě ovládá. Co když odejdou? Co když to ztratím? Co když...? Má láska se stává vězením. Má péče pouty. Čím víc miluji, tím víc svírám. A čím víc svírám, tím víc mi uniká mezi prsty. Pak to přijde. Ztráta. To, čeho jsem se bál. Bolí to. Ale v té bolesti objevuji pravdu - nedržel jsem, ale byl držen. Strachem. Učím se umění otevřené dlaně. Milovat bez vlastnění. Mít bez lpění. Je to těžší, ale svobodnější. Pro mě i pro ně. Paradox - když pustím, často se to vrátí. Když nedržím, mám víc. Energie strachu se mění v energii důvěry. A důvěra? Ta tvoří prostor pro skutečnou lásku.",
        "storySummary": "Příběh ukazuje, jak ochota pustit a důvěřovat proměňuje bolest ze ztráty v prostor pro růst, svobodu a nové začátky."
    },
    {
        "number": 61,
        "title": "Omezení vs. Možnosti",
        "frequency": "Frekvence 'Nemám Žádné Možnosti'",
        "core": "🔓 Každé omezení je příležitostí k objevení nových možností.",
        "experience": "🌈 Dnes hledej možnosti tam, kde je obvykle nevidíš.",
        "oxymoron": "🔄 Omezení jsou možnosti v přestrojení",
        "canon": "📖 Kdo vidí možnosti, ten je nikdy neztratí.",
        "catharsis": "🌊 Úleva z puštění pocitu omezení",
        "reality": "🌍 Svět je plný možností, stačí je jen vidět a využít.",
        "irony": "😅 Snažíš se uniknout omezením, ale ve skutečnosti tě omezují jen tvé vlastní myšlenky.",
        "sarcasm": "🙄 Jo, protože mít omezené možnosti je vždycky lepší než mít neomezené možnosti a nevědět, co s nimi.",
        "essence": "Když objevíme svou vnitřní sílu a možnosti, můžeme překonat i zdánlivě nepřekonatelné překážky. Omezení často existují jen v naší mysli.",
        "story": "David bez praku. \"Jsem bezmocný.\" Systém je silnější. Okolnosti mocnější. Ostatní mají moc. Já? Jsem list ve větru. Bezvýznamný. Bezmocný. Vzdávám se dřív, než začnu. Proč bojovat s větrnými mlýny? Rezignace je pohodlnější než odpor. Jsem oběť s naučenou bezmocností. Pak vidím mravence. Nese list desetkrát větší. Neřeší, že je malý. Prostě nese. Krok za krokem. Vytrvale. Začínám hledat svou moc. Malou. Skrytou. Ale existující. Moc volby. Moc reakce. Moc jednat v rámci možností. Osobní síla není v ovládání světa. Je v ovládání své reakce na svět. Energie bezmoci se mění v energii možností. A možnosti? Ty jsou všude. I pro mravence.",
        "storySummary": "Příběh ukazuje, jak změna postoje a hledání vlastní síly proměňuje pocit bezmoci v odvahu a schopnost tvořit nové možnosti."
    },
    {
        "number": 62,
        "title": "Pochybnosti vs. Víra",
        "frequency": "Frekvence 'Nevěřím, Že To Dokážu'",
        "core": "🙏 Víra v sebe je prvním krokem k úspěchu.",
        "experience": "🌟 Dnes věř v sebe a ve své schopnosti.",
        "oxymoron": "🔄 Pochybnosti jsou víra v neúspěch",
        "canon": "📖 Kdo věří, ten dokáže.",
        "catharsis": "🔥 Úleva z puštění pochybností a strachu z neúspěchu",
        "reality": "⏳ Víra a vytrvalost vedou k úspěchu.",
        "irony": "😅 Bojíš se neúspěchu, ale ve skutečnosti je neúspěch jen příležitostí k učení a růstu.",
        "sarcasm": "🙃 Jo, protože nevěřit si a bát se selhání je vždycky lepší než mít víru v sebe a uspět.",
        "essence": "Víra v sebe a odvaha rozhodovat se i s rizikem chyby jsou klíčem k úspěchu a vnitřní jistotě, pochyby nás brzdí.",
        "story": "Kompas, který se točí. \"Nevěřím si.\" Každé rozhodnutí zpochybňuji. Každý krok beru zpět. Jsem jako kompas v magnetické bouři - točím se dokola. Hledám jistotu venku. V názorech druhých. V příručkách. V pravidlech. Ale čím víc hledám, tím míň nacházím. Jsem ztracený ve vlastním životě. Pak přijde situace, kdy se musím rozhodnout sám. Teď. Bez rádců. Bez jistoty. Zavřu oči, nadechnu se a... rozhodnu. A svět se nezhroutil. Možná to nebylo perfektní rozhodnutí. Ale bylo moje. V tom je síla. V tom je začátek důvěry. Vnitřní jistota neroste z perfektních rozhodnutí. Roste z ochoty rozhodovat. Energie pochybností se mění v energii jednání. A v jednání nacházím, co jsem hledal - důvěru v sebe.",
        "storySummary": "Příběh ukazuje, jak rozhodování navzdory pochybám a převzetí odpovědnosti za vlastní volby vede k důvěře v sebe a vnitřní síle."
    },
    {
        "number": 63,
        "title": "Závislost na názorech ostatních vs. Sebevědomí",
        "frequency": "Frekvence 'Co Si O Mně Myslí Ostatní?'",
        "core": "🛡️ Sebevědomí tě chrání před vlivem názorů ostatních.",
        "experience": "💪 Dnes se zaměř na to, co si o sobě myslíš ty, ne ostatní.",
        "oxymoron": "🔄 Závislost na názorech je svoboda v otroctví",
        "canon": "📖 Kdo si váží sám sebe, ten není závislý na názorech ostatních.",
        "catharsis": "🌊 Úleva z puštění potřeby být schválen ostatními",
        "reality": "🪞 Skutečné sebevědomí přichází zevnitř, ne z vnějších zdrojů.",
        "irony": "😏 Snažíš se zapadnout, ale ve skutečnosti jsi už teď jedinečný.",
        "sarcasm": "🙄 Jo, protože závislost na názorech ostatních je vždycky lepší než mít vlastní názor a stát si za ním.",
        "essence": "Skutečné sebevědomí a autenticita přinášejí svobodu a přitahují ty správné lidi, závislost na názorech ostatních nás vzdaluje od sebe sama.",
        "story": "Tanec pro publikum. \"Musím se líbit.\" Každé gesto je vypočítané. Každé slovo zvážené. Jsem herec, který nikdy neodchází z jeviště. Publikum musí tleskat. Měním se podle očekávání. Pro každého jiná verze. Jsem tolik lidí, že zapomínám, kdo jsem. Identita se rozpouští v potřebu souhlasu. Pak přijde vyčerpání. Nemůžu dál hrát. Masky padají. Stojím nahý před světem a čekám konec. Ale některým se líbím víc. Objevuji paradox - autenticita přitahuje víc než dokonalost. Když jsem sám sebou, přitahuji ty správné. Ne všechny, ale správné. Potřeba souhlasu je vězení. Autenticita je svoboda. Energie předstírání se mění v energii bytí. A v bytí nacházím něco, co jsem nehledal - sám sebe. A s tím i ty, kteří mě přijímají takového, jaký jsem.",
        "storySummary": "Příběh ukazuje, jak autenticita a upuštění od masek vedou k přijetí sebe sama a k hlubším vztahům s těmi, kteří nás přijímají skutečné."
    },
    {
        "number": 64,
        "title": "Strach z neúspěchu vs. Odvaha k pokusu",
        "frequency": "Frekvence 'Co Když To Nepůjde'",
        "core": "🦁 Odvaha je klíčem k překonání strachu z neúspěchu.",
        "experience": "🏆 Dnes se pokus o něco, co tě děsí, ale zároveň vzrušuje.",
        "oxymoron": "🔄 Neúspěch je jen krok na cestě k úspěchu",
        "canon": "📖 Kdo se nebojí neúspěchu, ten se nebojí ani úspěchu.",
        "catharsis": "🌈 Úleva z puštění strachu z neúspěchu",
        "reality": "⏳ Každý pokus tě přibližuje k úspěchu.",
        "irony": "😅 Bojíš se neúspěchu, ale ve skutečnosti je neúspěch tvým nejlepším učitelem.",
        "sarcasm": "🙃 Jo, protože bát se neúspěchu a nikdy to nezkusit je vždycky nejlepší volba.",
        "essence": "Odvaha zkoušet nové věci a přijímat chyby jako učitele vede k růstu, svobodě a vnitřnímu klidu, strach z neúspěchu nás paralyzuje.",
        "story": "Učitel jménem chyba. \"Nesmím selhat.\" Perfekcionalismus mě paralyzuje. Každý krok musí být správný. Každý pokus úspěšný. Selhání je smrt. Tak raději nestartuju. Život je série odložených startů. \"Až budu připravený.\" \"Až budu vědět.\" \"Až...\" Ale až nikdy nepřijde. A já stárnu s nesplněnými sny. Pak se to stane. Selžu. Veřejně. Ostudně. Totálně. Čekám konec světa. Ale slunce vychází. Lidé zapomínají. Život jde dál. V troskách selhání nacházím poklad - svobodu. Když se nebojím pádu, můžu létat. Selhání není konec - je to učitel. Začínám sbírat selhání jako zkušenosti. Každé mě učí. Posouvá. Formuje. Energie strachu se mění v energii růstu. A růst? Ten se bez selhání neobejde. Přijímám své nedokonalosti jako součást cesty. A v tom přijetí nacházím klid - ten vnitřní stav nula, kde všechno začíná i končí.",
        "storySummary": "Příběh ukazuje, jak přijetí selhání jako součásti cesty přináší svobodu, odvahu a vnitřní klid potřebný pro skutečný růst."
    }
]

# Update comment to reflect completion
# All 64 inner states are now loaded - Czech version complete!

@api_router.get("/states")
async def get_all_states():
    """Get all inner states"""
    return {"states": INNER_STATES, "total": len(INNER_STATES)}

@api_router.post("/divine")
async def perform_divination(request: DivinationRequest):
    """Perform divination and return random inner state"""
    try:
        # Select random state
        selected_state_data = random.choice(INNER_STATES)
        selected_state = InnerState(**selected_state_data)
        
        # Create divination result
        result = DivinationResult(
            user_situation=request.situation,
            inner_state=selected_state
        )
        
        # Store in database
        await db.divinations.insert_one(result.dict())
        
        return result
    
    except Exception as e:
        logger.error(f"Error in divination: {e}")
        raise HTTPException(status_code=500, detail="Divination failed")

@api_router.get("/divinations")
async def get_user_divinations():
    """Get all user divination history"""
    try:
        divinations = await db.divinations.find().sort("timestamp", -1).to_list(50)
        return {"divinations": [DivinationResult(**div) for div in divinations]}
    except Exception as e:
        logger.error(f"Error retrieving divinations: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve divinations")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)