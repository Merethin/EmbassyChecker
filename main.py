import tqdm, sans, argparse, time, sys
from colorama import Fore, Style

def normalize(name: str) -> str:
    return name.lower().replace(" ", "_")

def queryRegionsByTag(client: sans.Client, tag: str) -> set[str]:
    response = client.get(sans.World("regionsbytag", tags=tag))
    regions = response.xml.find("./REGIONS")
    if regions.text is None:
        # No regions with said tag combination/tags do not exist
        return set()
    
    return set([normalize(r) for r in regions.text.split(",")])

def queryEmbassies(client: sans.Client, regionId: str) -> set[str]:
    result = []
    response = client.get(sans.Region(regionId, "embassies"))

    for embassy in response.xml.findall("./EMBASSIES/EMBASSY"):
        if "type" in embassy.attrib and embassy.attrib["type"] in ["denied", "rejected", "closing", "invited", "requested"]:
            continue
        result.append(normalize(embassy.text))

    return set(result)

def readRegions(filename: str | None) -> list[str]:
    if not filename:
        return []

    with open(filename, "r") as f:
        return [normalize(l.strip()) for l in f.readlines()]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-t", "--tags", default="fascist", help="A comma-separated list of tags to avoid.")
    parser.add_argument("-r", "--regions", help="A file containing regions to avoid.")
    parser.add_argument("-n", "--nation", help="Your main nation.", required=True)
    args = parser.parse_args()

    sans.set_agent(f"EmbassyChecker by Merethin, in use by {args.nation}")

    client = sans.Client()
    tags: list[str] = [normalize(tag) for tag in args.tags.split(",")]
    regions: list[str] = readRegions(args.regions)

    tagMap: dict[str, set[str]] = {}
    regionMap: dict[str, list[str]] = {}

    for tag in tqdm.tqdm(tags, desc="Finding tagged regions"):
        taggedRegions = queryRegionsByTag(client, tag)
        tagMap[tag] = taggedRegions
        time.sleep(1)

    for region in tqdm.tqdm(regions, desc="Checking blacklisted embassies"):
        embassies = queryEmbassies(client, region)
        for embassy in embassies:
            if embassy not in regionMap:
                regionMap[embassy] = []
            regionMap[embassy].append(region)
        time.sleep(1)

    try:
        while True:
            targetRegion = normalize(input("Enter region to check (Ctrl-C to exit): "))
            targetEmbassies = queryEmbassies(client, targetRegion)

            # first check: does the region have any bad tags
            firstCheckPassed = True
            print(f'{Fore.WHITE}\u2e30 Checking for bad tags in target region{Style.RESET_ALL}')

            for tag, recipients in tagMap.items():
                if targetRegion in recipients:
                    print(f'{Fore.RED + Style.BRIGHT}!!! {targetRegion} is tagged {tag}{Style.RESET_ALL}')
                    firstCheckPassed = False

            if firstCheckPassed:
                print(f'{Fore.GREEN}\u2713 No bad tags found in target region!{Style.RESET_ALL}')

            # second check: do the region's embassies have any bad tags
            secondCheckPassed = True
            print(f'{Fore.WHITE}\u2e30 Checking for bad tags in embassied regions{Style.RESET_ALL}')

            for embassyRegion in targetEmbassies:
                for tag, recipients in tagMap.items():
                    if embassyRegion in recipients:
                        print(f'{Fore.RED + Style.BRIGHT}!! embassy region {embassyRegion} is tagged {tag}{Style.RESET_ALL}')
                        secondCheckPassed = False

            if secondCheckPassed:
                print(f'{Fore.GREEN}\u2713 No bad tags found in embassied regions!{Style.RESET_ALL}')

            # third check: does the region have any embassies with blacklisted regions
            thirdCheckPassed = True
            print(f'{Fore.WHITE}\u2e30 Checking for embassies with blacklisted regions{Style.RESET_ALL}')

            for badRegion in regionMap.get(targetRegion, []):
                print(f'{Fore.RED + Style.BRIGHT}!! embassy region {badRegion} is blacklisted{Style.RESET_ALL}')
                thirdCheckPassed = False

            if thirdCheckPassed:
                print(f'{Fore.GREEN}\u2713 No embassies with blacklisted regions found!{Style.RESET_ALL}')

            # fourth check: does the region have any second-degree embassies with blacklisted regions
            fourthCheckPassed = True
            print(f'{Fore.WHITE}\u2e30 Checking for second-degree embassies with blacklisted regions{Style.RESET_ALL}')

            for embassyRegion in targetEmbassies:
                for badRegion in regionMap.get(embassyRegion, []):
                    print(f'{Fore.YELLOW + Style.BRIGHT}! embassy region {embassyRegion} has an embassy with blacklisted region {badRegion}{Style.RESET_ALL}')
                    fourthCheckPassed = False

            if fourthCheckPassed:
                print(f'{Fore.GREEN}\u2713 No second-degree embassies with blacklisted regions found!{Style.RESET_ALL}')
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
