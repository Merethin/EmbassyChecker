# EmbassyChecker

A small tool to audit the embassy list of a region, checking for specific tags and regions to avoid.

## Setup

Create a virtual environment and enter it:

```
python -m venv venv
source venv/bin/activate
```

Install the required packages:
```
pip install -r requirements.txt
```

## Usage

Run the following command:

`python main.py -n NATION_NAME [-t TAGS] [-r BLACKLIST_REGIONS_FILE]`

where:
- NATION_NAME is your main nation name, used to identify yourself to NationStates when using the API.
- TAGS is optionally a comma-separated list of tags to avoid (case-insensitive). If a tag has several words, replace any spaces with underscores (General Assembly -> General_Assembly). If not provided, this argument will default to the tag 'Fascist'.
- BLACKLIST_REGIONS_FILE is optionally the path to a text file containing a newline-separated list of regions to avoid. If not provided, the program shall not check against any blacklist regions.

On startup, the program will take a bit of time to query the API shard `regionsbytag` for each tag provided, as well as the API shard `embassies` for each blacklisted region.

After that, it will ask for a region to audit the embassy list of. Several checks will be performed, and after output is presented, it will ask for the next region to audit, looping until you hit Ctrl+C to exit.

## Checks

- First Check: Bad Tags in Target Region

The program will first check whether the region to audit has any of the "bad tags" provided. Ideally, this shouldn't be the case in the first place.

- Second Check: Bad Tags in Embassied Regions

After this, the program will go through the region to audit's embassy list and check if _they_ have any of the "bad tags" provided.

- Third Check: Embassies with Blacklisted Regions

Afterwards, the program will go through the region to audit's embassy list and check if any of those regions are blacklisted. If you haven't provided a list of blacklisted regions, this check will return "No embassies with blacklisted regions found!" no matter what.

- Fourth Check: Second-Degree Embassies with Blacklisted Regions

Lastly, the program will go through the region to audit's embassy list and check if any of _those_ regions have embassies with any blacklisted region, meaning that the region to audit would have second-degree embassies with them. If you haven't provided a list of blacklisted regions, this check will return "No second-degree embassies with blacklisted regions found!" no matter what.