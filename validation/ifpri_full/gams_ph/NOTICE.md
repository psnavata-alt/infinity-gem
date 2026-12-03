# Notice: IFPRI model code (GNU GPL v2)

The `.GMS`, `.DAT` and `.inc` files in this folder (and in the other `validation/ifpri*/gams_ph/` folders) are IFPRI's
*Extended Standard Recursive Dynamic CGE Modeling System, Version 2.00* (July 2005; Thurlow's extension of Lofgren,
Harris and Robinson 2002), taken from the public GitHub copy `uw-windc/IFPRI_model`, and released by IFPRI under the
GNU General Public License, version 2.

As condition 2 of the GPL requires, the modified files say so at the top and mark each change where it is made. In this
full-size package: (1) the data file is the full 2023 Philippine SAM (`ph_data.gms`) instead of the original South African
data; (2) a validation block is appended at the end; (3) the calibration of the Armington shift parameter `alphaq0` is
restricted to the domain `$(CM AND CD)`, the domain of the only equation that uses it (the original domain `$CM` divides by
zero for an imported commodity with no domestic sales); (4) the MCP solver is a command-line choice (PATH by default) and
every test solve starts from the saved base solution. No model equation was changed. `README.md` in the folder above
explains each change.

These files are distributed under the GNU GPL v2, not under the MIT licence of the rest of this repository. The full text of
the GPL v2 is in `LICENSES/GPL-2.0-only.txt` at the root of this repository (also at
https://www.gnu.org/licenses/old-licenses/gpl-2.0.html).
