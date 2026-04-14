   *                                              
 (  `           )       (                         
 )\))(   (   ( /(    (  )\                        
((_)()\  )\  )\())  ))\((_)(                      
(_()((_)((_)((_)\  /((_)   )\                     
|  \/  | (_)| |(_)(_))    ((_)                    
| |\/| | | || / / / -_)   (_-<                    
|(|  |_| |_||_\_\ \___|   /__/                    
 )\ )                                        (    
(()/(     (   (       )         (  (     (   )\ ) 
 /(_))   ))\  )(   ( /(   (     )\))(   ))\ (()/( 
(_))_   /((_)(()\  )(_))  )\ ) ((_))\  /((_) ((_))
 |   \ (_))   ((_)((_)_  _(_/(  (()(_)(_))   _| | 
 | |) |/ -_) | '_|/ _` || ' \))/ _` | / -_)/ _` | 
 |__)/ (___| |(|  \__,_||_||_( \__, | \___|\__,_| 
 ( /(  )\ )   )\ )  (  (     )\|)__/   (          
 )\())(()/(  (()/(  )\))(   (()/(  (   )\   (     
((_)\  /(_))  /(_))((_)()\   /(_)) )\ ((_) ))\    
 _((_)(_))_  (_))_| (()((_) (_))_|((_) _  /((_)   
| || | |   \ | |_    | __|  | |_   (_)| |(_))     
| __ | | |) || __|   |__ \  | __|  | || |/ -_)    
|_|(_| |___/ |_|     |(__/  |_|    |_||_|\___|    
   )\              )  )\ (           (   (        
((((_)(   (     ( /( ((_))\ )  (    ))\  )(       
 )\ _ )\  )\ )  )(_)) _ (()/(  )\  /((_)(()\      
 (_)_\(_)_(_/( ((_)_ | | )(_))((_)(_))   ((_)     
  / _ \ | ' \))/ _` || || || |(_-</ -_) | '_|     
 /_/ \_\|_||_| \__,_||_| \_, |/__/\___| |_|       
                         |__/                     

---Installation---

1.extract zip/download all from github into wherever
2.ensure your python has all modules installed (they are listed at the top of the various python files)
3.run main.py
4.PROFIT

---tl;dr---
This program allows an easy clickthrough of the structure of hdf5 files, including .h5 and .nxs. It also allows for a user to compare two to four of these files, and highlights the variables which are different between them.


TOP TABS
There are two different screens for this GUI, Viewer and Compare. Each has its own function.

*****Viewer*****
---Select Folder Button---
This folder should contain your target hdf5 files. Once a directory is selected, the available files will be selectable from the dropdown menu to the right of this button.

---Structure Viewer Window---
To the lower left is a tall rectangle, where the structure of your .hdf5 file will appear when it is selected via the dropdown menu. 

---Variable Plot Window---
The large section on the right will display properties of selected variables, and plot them if they are large than a single point.

*****Compare*****
---Select Folder Button---
As above. You do not need to load the folder again when switching between tabs.

---Dropdown Boxes and Run Comparison---
There are 4 dropdown boxes. One file can be selected for each of these boxes. When the run comparison box is clicked, a table of the differences between the selected spectra will be generated. The colour coding of the rows indicates the scale of the difference between the rows:
Green - The difference between these values is <0.1. This means it is likely the difference is either non-existent or negligible
Yellow - The difference between these values is 0.1<N<1. This means the difference could be significant or could still possibly be normal fluctuation
Red - The difference between the values is 1<. This is probably a real difference.
White - This is not a scalar number.

If the variable is a continuous spectra, it will be reported in the index column.


Scroll down for a crab

                            e$$$      .c.                 *Crab*
                          4$$$$     ^$$$$$.
                          $$$$        $$$$$.
                         .$$$$         $$$$$
                      z$$$$$$$$       $$$$$$b
                     $$$$$$""          *$$$$$$.
                     $$$$$                $$$$$r
            \        $$$*     dc    ..    '$$$$b
            4       $$$F      $F    $%     $$$$$       4
            'r     4$$$L  .e$$$$$$$$$$bc    $$$$r      $
             $.    '$$$$z$$$$$$$$$$$$$$$$$..$$$$$     z$
             $$$c   $$$$$$$$$$$$$$$$$$$$$$$$$$$$F  .d$$*
               "$$$. $$$$$$$$$$$$$$$$$$$$$$$$$$P z$$$"
                  "$$b$$$$$$$$$$$$$$$$$$$$$$$$$d$$*
                     "$$$$$$$$$$$$$$$$$$$$$$$$$P"
         ^         .d$$$$$$$$$$$$$$$$$$$$$$$$"
          "e   .e$$$$*"$$$$$$$$$$$$$$$$$$$$$$$$$$e..  e"
           *$$$$P"     ^$$$$$$$$$$$$$$$$$$$$P ""**$$$$
            *"          $$$$$$$$$$$$$$$$$$$P
                      .$$"*$$$$$$$$$$$$P**$$e
                     z$P   J$$$$$$$$$$$e.  "$$c     .
                    d$" .$$$$$$*""""*$$$$$F  "$$. .P
             ^%e.  $$   4$$$"          ^$$     "$$"
                "*$*     "$b           $$"       ^
                           $r          $
                            ".        $    Gilo94'
                             ^
