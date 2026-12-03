"""9-reel series data: 'Mulank ke upay, reason ke saath' - why-chain, free remedy, Vastu tip per mulank."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
from links import mulank_card

if __name__ == "__main__":
    cards = [mulank_card(n) for n in range(1, 10)]
    if "--json" in sys.argv:
        print(json.dumps(cards, ensure_ascii=False, indent=1))
    else:
        for c in cards:
            print(f"MULANK {c['mulank']} ({c['planet']}) - born on {', '.join(map(str, c['birth_days']))}")
            for w in c["why_chain"]:
                print("   why:", w)
            print("   remedy:", c["remedy"]); print("   home:", c["vastu_tip"]); print()
