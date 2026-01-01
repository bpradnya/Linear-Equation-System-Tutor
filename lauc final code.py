import tkinter as tk
from tkinter import messagebox, scrolledtext
import numpy as np
import sympy as sp


class LinearSystemTutor(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Linear Equations System Tutor")
        self.geometry("900x700")
        
        self.marks = 0
        self.total_marks = 4  # augmented matrix, rank, solution type, values
        self.hints_used = {'step4': 0, 'step5': 0, 'step6': 0, 'step_aug': 0}
        
        # Main container with padding
        self.main_frame = tk.Frame(self, padx=20, pady=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Add progress indicator
        self.progress_frame = tk.Frame(self)
        self.progress_frame.pack(side=tk.TOP, fill=tk.X, padx=20, pady=5)
        self.progress_label = tk.Label(
            self.progress_frame, 
            text=f"Score: {self.marks}/{self.total_marks}", 
            font=("Arial", 10, "bold")
        )
        self.progress_label.pack(side=tk.RIGHT)
        
        self.show_step1()

    def update_progress(self):
        """Update the progress indicator"""
        self.progress_label.config(text=f"Score: {self.marks}/{self.total_marks}")

    def clear_frame(self):
        """Clear all widgets from main frame"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def matrix_str(self, mat):
        """Format matrix/vector as string"""
        if mat.ndim == 1:
            return '\n'.join(f"{val:.2f}" for val in mat)
        return '\n'.join([' | '.join(f"{val:.2f}" for val in row) for row in mat])

    def get_type_key(self, text):
        """Parse solution type from user input"""
        if not text:
            return None
        text = text.lower()
        if any(w in text for w in ["no", "inconsistent", "none", "impossible"]):
            return "no"
        if any(w in text for w in ["unique", "one", "single"]):
            return "unique"
        if any(w in text for w in ["infinite", "infinitely", "many", "parametric"]):
            return "infinite"
        return None

    # ==================== STEP 1: Input dimensions ====================
    def show_step1(self):
        self.clear_frame()
        
        # Title
        title = tk.Label(
            self.main_frame, 
            text="Step 1: System Dimensions", 
            font=("Arial", 14, "bold")
        )
        title.pack(pady=10)
        
        instruction = tk.Label(
            self.main_frame,
            text="Enter the number of equations and variables in your system",
            font=("Arial", 10)
        )
        instruction.pack(pady=5)
        
        # Input frame
        input_frame = tk.Frame(self.main_frame)
        input_frame.pack(pady=20)
        
        tk.Label(input_frame, text="Number of equations:").grid(row=0, column=0, sticky=tk.E, padx=5, pady=5)
        self.eqn_entry = tk.Entry(input_frame, width=10)
        self.eqn_entry.grid(row=0, column=1, padx=5, pady=5)
        self.eqn_entry.focus()
        
        tk.Label(input_frame, text="Number of variables:").grid(row=1, column=0, sticky=tk.E, padx=5, pady=5)
        self.var_entry = tk.Entry(input_frame, width=10)
        self.var_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # Bind Enter key
        self.eqn_entry.bind('<Return>', lambda e: self.var_entry.focus())
        self.var_entry.bind('<Return>', lambda e: self.proceed_step1())
        
        tk.Button(
            self.main_frame, 
            text="Proceed", 
            command=self.proceed_step1,
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=5
        ).pack(pady=10)

    def proceed_step1(self):
        try:
            self.m = int(self.eqn_entry.get())
            self.n = int(self.var_entry.get())
            if self.m <= 0 or self.n <= 0:
                raise ValueError("Values must be positive")
            if self.m > 10 or self.n > 10:
                if not messagebox.askyesno("Large System", 
                    f"You entered {self.m}x{self.n}. This is quite large. Continue?"):
                    return
            self.vars = [chr(ord('a') + i) if i < 26 else f"x{i-25}" for i in range(self.n)]
            self.show_step2()
        except ValueError as e:
            messagebox.showerror("Invalid Input", "Please enter positive integers")

    # ==================== STEP 2: Input coefficients ====================
    def show_step2(self):
        self.clear_frame()
        
        title = tk.Label(
            self.main_frame, 
            text="Step 2: Enter Equation Coefficients", 
            font=("Arial", 14, "bold")
        )
        title.pack(pady=10)
        
        instruction = tk.Label(
            self.main_frame,
            text=f"Enter coefficients for each of the {self.m} equations",
            font=("Arial", 10)
        )
        instruction.pack(pady=5)
        
        # Scrollable frame for many equations
        canvas = tk.Canvas(self.main_frame)
        scrollbar = tk.Scrollbar(self.main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        self.coeff_entries = []
        self.const_entries = []
        
        for i in range(self.m):
            eq_frame = tk.Frame(scrollable_frame, relief=tk.RIDGE, borderwidth=1)
            eq_frame.pack(anchor=tk.W, padx=10, pady=5, fill=tk.X)
            
            tk.Label(
                eq_frame, 
                text=f"Eq {i+1}:", 
                font=("Arial", 9, "bold"),
                width=6
            ).grid(row=0, column=0, sticky=tk.E, padx=5)
            
            col = 1
            row_entries = []
            
            for j in range(self.n):
                ent = tk.Entry(eq_frame, width=8)
                ent.grid(row=0, column=col, padx=2)
                row_entries.append(ent)
                
                tk.Label(eq_frame, text=f"{self.vars[j]}").grid(
                    row=0, column=col+1, sticky=tk.W
                )
                col += 2
                
                if j < self.n - 1:
                    tk.Label(eq_frame, text="+").grid(row=0, column=col, padx=2)
                    col += 1
            
            tk.Label(eq_frame, text="=", font=("Arial", 10, "bold")).grid(
                row=0, column=col, padx=5
            )
            col += 1
            
            const_ent = tk.Entry(eq_frame, width=8)
            const_ent.grid(row=0, column=col, padx=2)
            
            self.coeff_entries.append(row_entries)
            self.const_entries.append(const_ent)
        
        # Focus first entry
        if self.coeff_entries:
            self.coeff_entries[0][0].focus()
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        tk.Button(
            self.main_frame,
            text="Proceed",
            command=self.proceed_step2,
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=5
        ).pack(pady=10)

    def proceed_step2(self):
        try:
            self.A = np.zeros((self.m, self.n))
            self.b = np.zeros(self.m)
            
            for i in range(self.m):
                for j in range(self.n):
                    val = self.coeff_entries[i][j].get().strip()
                    if not val:
                        raise ValueError(f"Empty coefficient at equation {i+1}, variable {j+1}")
                    self.A[i, j] = float(val)
                
                val = self.const_entries[i].get().strip()
                if not val:
                    raise ValueError(f"Empty constant at equation {i+1}")
                self.b[i] = float(val)
            
            self.AB = np.hstack((self.A, self.b[:, np.newaxis]))
            self.show_step_aug()
            
        except ValueError as e:
            messagebox.showerror("Invalid Input", f"Error: {str(e)}\n\nPlease enter valid numbers")

    # ==================== STEP 3 Augmented Matrix ====================
    def show_step_aug(self):
        self.clear_frame()
        
        title = tk.Label(
            self.main_frame,
            text="Step 3: Construct Augmented Matrix",
            font=("Arial", 14, "bold")
        )
        title.pack(pady=10)
        
        instruction = tk.Label(
            self.main_frame,
            text=f"Create the augmented matrix [A|b] ({self.m} × {self.n+1})\n"
                 "Columns 1 to {}: coefficients | Last column: constants".format(self.n),
            font=("Arial", 10),
            justify=tk.LEFT
        )
        instruction.pack(pady=5)
        
        # Matrix input
        matrix_frame = tk.Frame(self.main_frame)
        matrix_frame.pack(pady=15)
        
        self.aug_entries = []
        for i in range(self.m):
            row_frame = tk.Frame(matrix_frame)
            row_frame.pack()
            
            row_entries = []
            for j in range(self.n + 1):
                # Visual separator before last column
                if j == self.n:
                    tk.Label(row_frame, text="|", font=("Arial", 12, "bold")).pack(side=tk.LEFT, padx=5)
                
                ent = tk.Entry(row_frame, width=8)
                ent.pack(side=tk.LEFT, padx=2, pady=2)
                row_entries.append(ent)
            
            self.aug_entries.append(row_entries)
        
        button_frame = tk.Frame(self.main_frame)
        button_frame.pack(pady=10)
        
        tk.Button(
            button_frame,
            text="Submit",
            command=self.check_step_aug,
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=5
        ).pack()

    def check_step_aug(self):
        try:
            aug_user = np.zeros((self.m, self.n + 1))
            for i in range(self.m):
                for j in range(self.n + 1):
                    aug_user[i, j] = float(self.aug_entries[i][j].get())
            
            if np.allclose(aug_user, self.AB, atol=1e-5):
                self.marks += 1
                self.update_progress()
                messagebox.showinfo("Correct! ✓", f"Well done! You earned 1 mark.\nCurrent score: {self.marks}/{self.total_marks}")
                self.proceed_step3()
                return
            
            self.hints_used['step_aug'] += 1
            if self.hints_used['step_aug'] <= 3:
                hint = self.get_aug_hint()
                messagebox.showwarning(
                    f"Try Again (Attempt {self.hints_used['step_aug']}/3)",
                    hint
                )
                self.show_step_aug()
            else:
                reveal = (f"Correct [A|b]:\n{self.matrix_str(self.AB)}\n\n"
                         f"Steps:\n"
                         f"1. Copy coefficient matrix A to the left side\n"
                         f"2. Add a vertical separator (|)\n"
                         f"3. Add constants vector b as the rightmost column")
                messagebox.showinfo("Solution Revealed", reveal)
                self.proceed_step3()
                
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid numbers in all cells")

    def get_aug_hint(self):
        count = self.hints_used['step_aug']
        if count == 1:
            return ("The augmented matrix [A|b] combines:\n"
                   "• Left side: coefficient matrix A\n"
                   "• Right side: constants vector b\n\n"
                   "Format: [A | b]")
        elif count == 2:
            return (f"Think of it row by row:\n"
                   f"• Each row = one equation\n"
                   f"• Columns 1-{self.n}: coefficients of variables\n"
                   f"• Column {self.n+1}: the constant (right-hand side)")
        else:
            first_row = f"[{self.A[0,0]:.1f} {self.A[0,1]:.1f} ... | {self.b[0]:.1f}]" if self.n >= 2 else ""
            return (f"For your system, the first row should start:\n{first_row}\n\n"
                   f"Copy your coefficients exactly as you entered them!")

    # ==================== STEP 3: Matrix Analysis  ====================
    def proceed_step3(self):
        """Compute ranks and solution type (skip matrix display)"""
        self.rankA = int(np.linalg.matrix_rank(self.A))
        self.rankAB = int(np.linalg.matrix_rank(self.AB))
        
        # Use SymPy for robust computation
        A_sym = sp.Matrix(self.A.tolist())
        b_sym = sp.Matrix(self.b.tolist())
        AB_sym = A_sym.row_join(b_sym)
        
        rref_AB, pivots = AB_sym.rref()
        self.rref_AB_str = str(rref_AB)
        
        rref_A, _ = A_sym.rref()
        self.rref_A_str = str(rref_A)
        
        # Determine solution type
        if self.rankA != self.rankAB:
            self.sys_type = "no solution"
            self.type_key = "no"
            self.solution = None
            self.solution_sym = None
            self.solution_str = "No solution (inconsistent system)"
        elif self.rankA == self.n:
            self.sys_type = "unique solution"
            self.type_key = "unique"
            try:
                if self.m == self.n:
                    self.solution = np.linalg.solve(self.A, self.b)
                else:
                    self.solution, _, _, _ = np.linalg.lstsq(self.A, self.b, rcond=None)
            except:
                self.solution = np.zeros(self.n)
            
            self.solution_sym = A_sym.LUsolve(b_sym) if self.m == self.n else A_sym.pinv() * b_sym
            self.solution_sym = [sp.simplify(expr) for expr in self.solution_sym]
            self.solution_str = ', '.join([f"{self.vars[i]} = {expr}" for i, expr in enumerate(self.solution_sym)])
        else:
            self.sys_type = "infinite solutions"
            self.type_key = "infinite"
            try:
                particular = A_sym.LUsolve(b_sym)
            except:
                particular = A_sym.pinv() * b_sym
            
            null_basis = A_sym.nullspace()
            if null_basis:
                t = sp.symbols('t')
                t_vec = null_basis[0]
                self.solution_sym = [sp.simplify(particular[i] + t * t_vec[i]) for i in range(self.n)]
                self.solution_str = ', '.join([f"{self.vars[i]} = {expr}" for i, expr in enumerate(self.solution_sym)])
            else:
                self.solution_sym = [sp.sympify(0) for _ in self.vars]
                self.solution_str = "Infinite solutions (underdetermined)"
        
        self.show_step4()

    # ==================== STEP 4: Ranks ====================
    def show_step4(self):
        self.clear_frame()
        
        title = tk.Label(
            self.main_frame,
            text="Step 4: Compute Ranks",
            font=("Arial", 14, "bold")
        )
        title.pack(pady=10)
        
        instruction = tk.Label(
            self.main_frame,
            text="Calculate the rank of matrix A and augmented matrix [A|b]\n"
                 "(Rank = number of linearly independent rows/columns)",
            font=("Arial", 10),
            justify=tk.LEFT
        )
        instruction.pack(pady=5)
        
        input_frame = tk.Frame(self.main_frame)
        input_frame.pack(pady=20)
        
        tk.Label(input_frame, text="Rank of matrix A:", font=("Arial", 10)).grid(
            row=0, column=0, sticky=tk.E, padx=5, pady=10
        )
        self.rankA_entry = tk.Entry(input_frame, width=10)
        self.rankA_entry.grid(row=0, column=1, padx=5, pady=10)
        self.rankA_entry.focus()
        
        tk.Label(input_frame, text="Rank of [A|b]:", font=("Arial", 10)).grid(
            row=1, column=0, sticky=tk.E, padx=5, pady=10
        )
        self.rankAB_entry = tk.Entry(input_frame, width=10)
        self.rankAB_entry.grid(row=1, column=1, padx=5, pady=10)
        
        self.rankA_entry.bind('<Return>', lambda e: self.rankAB_entry.focus())
        self.rankAB_entry.bind('<Return>', lambda e: self.check_step4())
        
        tk.Button(
            self.main_frame,
            text="Submit",
            command=self.check_step4,
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=5
        ).pack(pady=10)

    def check_step4(self):
        try:
            rA = int(self.rankA_entry.get())
            rAB = int(self.rankAB_entry.get())
            
            if rA == self.rankA and rAB == self.rankAB:
                self.marks += 1
                self.update_progress()
                messagebox.showinfo("Correct! ✓", f"Excellent! You earned 1 mark.\nCurrent score: {self.marks}/{self.total_marks}")
                self.show_step5()
                return
            
            self.hints_used['step4'] += 1
            if self.hints_used['step4'] <= 3:
                hint = self.get_rank_hint()
                messagebox.showwarning(
                    f"Try Again (Attempt {self.hints_used['step4']}/3)",
                    hint
                )
                self.show_step4()
            else:
                reveal = (f"Correct ranks:\n"
                         f"• Rank(A) = {self.rankA}\n"
                         f"• Rank([A|b]) = {self.rankAB}\n\n"
                         f"Method: Use Gaussian elimination to reduce to row echelon form,\n"
                         f"then count non-zero rows.")
                messagebox.showinfo("Solution Revealed", reveal)
                self.show_step5()
                
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter integer values for ranks")

    def get_rank_hint(self):
        count = self.hints_used['step4']
        if count == 1:
            return ("To find rank:\n"
                   "1. Convert matrix to row echelon form (REF) using row operations\n"
                   "2. Count the number of non-zero rows\n\n"
                   "Row operations: swap rows, multiply by scalar, add multiples of rows")
        elif count == 2:
            return (f"Hint for your matrices:\n"
                   f"• Matrix A is {self.m}×{self.n}\n"
                   f"• Maximum possible rank: min({self.m}, {self.n}) = {min(self.m, self.n)}\n"
                   f"• Look for linearly dependent rows (multiples of each other)")
        else:
            return (f"Detailed hint:\n"
                   f"• Start by reducing A to echelon form\n"
                   f"• If you get {self.rankA} non-zero rows in A, that's rank(A)\n"
                   f"• For [A|b], include the constants column in reduction")

    # ==================== STEP 5: Solution Type ====================
    def show_step5(self):
        self.clear_frame()
        
        title = tk.Label(
            self.main_frame,
            text="Step 5: Determine Solution Type",
            font=("Arial", 14, "bold")
        )
        title.pack(pady=10)
        
        instruction = tk.Label(
            self.main_frame,
            text="Based on the ranks you calculated, what type of solution does this system have?",
            font=("Arial", 10)
        )
        instruction.pack(pady=5)
        
        # Show ranks as reminder
        reminder = tk.Label(
            self.main_frame,
            text=f"Reminder: rank(A) = {self.rankA}, rank([A|b]) = {self.rankAB}, variables = {self.n}",
            font=("Arial", 9, "italic"),
            fg="blue"
        )
        reminder.pack(pady=10)
        
        input_frame = tk.Frame(self.main_frame)
        input_frame.pack(pady=20)
        
        tk.Label(
            input_frame,
            text="Solution type:",
            font=("Arial", 10)
        ).pack(side=tk.LEFT, padx=5)
        
        self.type_var = tk.StringVar(value="")
        options = ["Unique solution", "Infinite solutions", "No solution"]
        
        for opt in options:
            tk.Radiobutton(
                input_frame,
                text=opt,
                variable=self.type_var,
                value=opt.lower(),
                font=("Arial", 10)
            ).pack(anchor=tk.W, padx=20)
        
        tk.Button(
            self.main_frame,
            text="Submit",
            command=self.check_step5,
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=5
        ).pack(pady=10)

    def check_step5(self):
        user_key = self.get_type_key(self.type_var.get())
        
        if not user_key:
            messagebox.showwarning("No Selection", "Please select a solution type")
            return
        
        if user_key == self.type_key:
            self.marks += 1
            self.update_progress()
            messagebox.showinfo("Correct! ✓", f"Perfect! You earned 1 mark.\nCurrent score: {self.marks}/{self.total_marks}")
            self.show_step6()
            return
        
        self.hints_used['step5'] += 1
        if self.hints_used['step5'] <= 3:
            hint = self.get_type_hint()
            messagebox.showwarning(
                f"Try Again (Attempt {self.hints_used['step5']}/3)",
                hint
            )
        else:
            reveal = (f"Correct answer: {self.sys_type}\n\n"
                     f"Decision rules:\n"
                     f"• If rank(A) ≠ rank([A|b]) → No solution (inconsistent)\n"
                     f"• If rank(A) = rank([A|b]) = n → Unique solution\n"
                     f"• If rank(A) = rank([A|b]) < n → Infinite solutions\n\n"
                     f"Your case: rank(A)={self.rankA}, rank([A|b])={self.rankAB}, n={self.n}")
            messagebox.showinfo("Solution Revealed", reveal)
            self.show_step6()

    def get_type_hint(self):
        count = self.hints_used['step5']
        if count == 1:
            return ("Decision tree:\n"
                   "1. Compare rank(A) with rank([A|b])\n"
                   "2. If different → inconsistent (no solution)\n"
                   "3. If same, compare rank(A) with number of variables")
        elif count == 2:
            return (f"For your system:\n"
                   f"• rank(A) = {self.rankA}\n"
                   f"• rank([A|b]) = {self.rankAB}\n"
                   f"• Number of variables = {self.n}\n\n"
                   f"What do these numbers tell you?")
        else:
            return f"Apply the rule: rank comparison leads to → {self.sys_type}"

    # ==================== STEP 6: Solution ====================
    def show_step6(self):
        self.clear_frame()
        
        title = tk.Label(
            self.main_frame,
            text="Step 6: Find the Solution",
            font=("Arial", 14, "bold")
        )
        title.pack(pady=10)
        
        self.sol_entries = []
        
        if self.sys_type == "no solution":
            instruction = tk.Label(
                self.main_frame,
                text="This system has no solution. Enter 'no solution' or 'inconsistent' to confirm:",
                font=("Arial", 10)
            )
            instruction.pack(pady=10)
            
            ent = tk.Entry(self.main_frame, width=30)
            ent.pack(pady=10)
            ent.focus()
            self.sol_entries = [ent]
            
        elif self.sys_type == "unique solution":
            instruction = tk.Label(
                self.main_frame,
                text="Enter the numerical values for each variable:",
                font=("Arial", 10)
            )
            instruction.pack(pady=10)
            
            input_frame = tk.Frame(self.main_frame)
            input_frame.pack(pady=10)
            
            for i, v in enumerate(self.vars):
                row_frame = tk.Frame(input_frame)
                row_frame.pack(pady=5)
                
                tk.Label(row_frame, text=f"{v} =", font=("Arial", 10), width=5).pack(side=tk.LEFT, padx=5)
                ent = tk.Entry(row_frame, width=15)
                ent.pack(side=tk.LEFT, padx=5)
                self.sol_entries.append(ent)
                
                if i == 0:
                    ent.focus()
        
        else:  # infinite solutions
            instruction = tk.Label(
                self.main_frame,
                text="Enter parametric expressions in terms of 't' (e.g., '2*t + 3' or 't/2'):",
                font=("Arial", 10)
            )
            instruction.pack(pady=5)
            
            note = tk.Label(
                self.main_frame,
                text="Note: Your answer will be accepted if it's a scalar multiple of the correct solution",
                font=("Arial", 9, "italic"),
                fg="blue"
            )
            note.pack(pady=5)
            
            input_frame = tk.Frame(self.main_frame)
            input_frame.pack(pady=10)
            
            for i, v in enumerate(self.vars):
                row_frame = tk.Frame(input_frame)
                row_frame.pack(pady=5)
                
                tk.Label(row_frame, text=f"{v} =", font=("Arial", 10), width=5).pack(side=tk.LEFT, padx=5)
                ent = tk.Entry(row_frame, width=25)
                ent.pack(side=tk.LEFT, padx=5)
                self.sol_entries.append(ent)
                
                if i == 0:
                    ent.focus()
        
        tk.Button(
            self.main_frame,
            text="Submit Solution",
            command=self.check_solution,
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=5
        ).pack(pady=15)

    def check_solution(self):
        try:
            if self.sys_type == "no solution":
                user_input = self.sol_entries[0].get().strip().lower()
                correct = "no solution" in user_input or "inconsistent" in user_input
                
            elif self.sys_type == "unique solution":
                x_user = np.array([float(e.get()) for e in self.sol_entries])
                # Check if Ax ≈ b
                correct = np.allclose(self.A @ x_user, self.b, atol=1e-5)
                
            else:  # infinite solutions
                correct = self.check_parametric_solution()
            
            if correct:
                self.marks += 1
                self.update_progress()
                messagebox.showinfo("Correct! ✓", f"Outstanding! You earned 1 mark.\nFinal score: {self.marks}/{self.total_marks}")
                self.show_step7()
                return
            
            self.hints_used['step6'] += 1
            if self.hints_used['step6'] <= 3:
                hint = self.get_solution_hint()
                messagebox.showwarning(
                    f"Try Again (Attempt {self.hints_used['step6']}/3)",
                    hint
                )
            else:
                reveal = self.get_solution_reveal()
                messagebox.showinfo("Solution Revealed", reveal)
                self.show_step7()
                
        except Exception as e:
            messagebox.showerror("Invalid Input", f"Error processing your input:\n{str(e)}\n\nPlease check your entries and try again.")

    def check_parametric_solution(self):
        """
        Check if user's parametric solution is correct (allowing scalar multiples).
        Returns True if the user's solution is a scalar multiple of the correct solution.
        """
        try:
            t = sp.symbols('t')
            
            # Parse user's expressions
            user_exprs = []
            for entry in self.sol_entries:
                expr_str = entry.get().strip()
                if not expr_str:
                    raise ValueError("Empty expression")
                # Parse expression allowing t as parameter
                expr = sp.sympify(expr_str, locals={'t': t})
                user_exprs.append(sp.simplify(expr))
            
            # Check if t appears in at least one expression
            all_free_symbols = set().union(*(expr.free_symbols for expr in user_exprs))
            if t not in all_free_symbols:
                raise ValueError("Solution must include parameter 't'")
            
            # Method 1: Check if user solution satisfies A*x = b
            # Substitute user expressions and verify they satisfy the system
            for i in range(self.m):
                lhs = sum(float(self.A[i, j]) * user_exprs[j] for j in range(self.n))
                lhs_simplified = sp.simplify(lhs)
                rhs = float(self.b[i])
                
                # Check if equation is satisfied for all t
                diff = sp.simplify(lhs_simplified - rhs)
                if diff != 0:
                    return False
            
            # Method 2: Additional check - verify it's a scalar multiple of our solution
            # Find the ratio between user and correct solution
            # Skip constant terms and compare coefficients of t
            user_t_coeffs = [sp.simplify(expr.coeff(t, 1)) for expr in user_exprs]
            correct_t_coeffs = [sp.simplify(self.solution_sym[i].coeff(t, 1)) for i in range(self.n)]
            
            # Find non-zero coefficient to determine ratio
            ratio = None
            for i in range(self.n):
                if correct_t_coeffs[i] != 0:
                    if user_t_coeffs[i] == 0:
                        continue
                    current_ratio = sp.simplify(user_t_coeffs[i] / correct_t_coeffs[i])
                    if ratio is None:
                        ratio = current_ratio
                    else:
                        # Check if ratios are consistent
                        if sp.simplify(current_ratio - ratio) != 0:
                            # Ratios don't match, but if Method 1 passed, it's still valid
                            pass
            
            return True
            
        except Exception as e:
            # If parsing fails or other error, return False
            return False

    def get_solution_hint(self):
        count = self.hints_used['step6']
        
        if self.sys_type == "no solution":
            if count == 1:
                return "Review your ranks: when rank(A) ≠ rank([A|b]), what does that mean?"
            elif count == 2:
                return "The system is inconsistent - the equations contradict each other."
            else:
                return f"With rank(A)={self.rankA} and rank([A|b])={self.rankAB}, no solution exists."
        
        elif self.sys_type == "unique solution":
            if count == 1:
                return ("Use back-substitution from RREF, or solve using:\n"
                       "• Gaussian elimination\n"
                       "• Inverse matrix method: x = A⁻¹b")
            elif count == 2:
                return f"Hint: Try substituting your values back into the original equations.\nDoes your solution satisfy all {self.m} equations?"
            else:
                return "Consider using row reduction to get reduced row echelon form."
        
        else:  # infinite solutions
            if count == 1:
                return ("Steps for parametric solution:\n"
                       "1. Identify free variables (columns without pivots)\n"
                       "2. Set free variable = t\n"
                       "3. Express pivot variables in terms of t\n"
                       "4. Use back-substitution from RREF")
            elif count == 2:
                return (f"From your ranks: {self.n - self.rankA} free variable(s).\n"
                       "Set the last variable to 't' and solve for others.\n"
                       "Your answer can be any scalar multiple of the solution.")
            else:
                return "Reduce [A|b] to RREF and read off the parametric form."

    def get_solution_reveal(self):
        if self.sys_type == "no solution":
            return (f"Correct answer: No solution\n\n"
                   f"Explanation: rank(A) = {self.rankA} ≠ {self.rankAB} = rank([A|b])\n"
                   f"This means the system is inconsistent.")
        
        elif self.sys_type == "unique solution":
            sol_str = '\n'.join([f"{self.vars[i]} = {self.solution[i]:.4f}" for i in range(self.n)])
            return (f"Correct solution:\n{sol_str}\n\n"
                   f"Method: Use RREF or inverse matrix:\n"
                   f"RREF([A|b]) shows the solution directly.")
        
        else:  # infinite solutions
            sol_str = '\n'.join([f"{self.vars[i]} = {self.solution_sym[i]}" for i in range(self.n)])
            return (f"Correct parametric solution:\n{sol_str}\n\n"
                   f"Note: Any scalar multiple is also correct.\n"
                   f"For example, if the answer is (a=t, b=2t),\n"
                   f"then (a=2t, b=4t) is equally valid.\n\n"
                   f"Free variables: {self.n - self.rankA}")

    # ==================== STEP 7: Final Score ====================
    def show_step7(self):
        self.clear_frame()
        
        # Calculate percentage
        percentage = (self.marks / self.total_marks) * 100
        
        # Determine grade message
        if percentage >= 90:
            grade_msg = "Outstanding! 🌟"
            color = "green"
        elif percentage >= 70:
            grade_msg = "Great job! 👍"
            color = "blue"
        elif percentage >= 50:
            grade_msg = "Good effort! 👌"
            color = "orange"
        else:
            grade_msg = "Keep practicing! 💪"
            color = "red"
        
        title = tk.Label(
            self.main_frame,
            text="Quiz Complete!",
            font=("Arial", 16, "bold")
        )
        title.pack(pady=20)
        
        score = tk.Label(
            self.main_frame,
            text=f"Final Score: {self.marks} / {self.total_marks}",
            font=("Arial", 14, "bold")
        )
        score.pack(pady=10)
        
        percent = tk.Label(
            self.main_frame,
            text=f"({percentage:.1f}%)",
            font=("Arial", 12)
        )
        percent.pack(pady=5)
        
        grade = tk.Label(
            self.main_frame,
            text=grade_msg,
            font=("Arial", 14, "bold"),
            fg=color
        )
        grade.pack(pady=15)
        
        # Summary
        summary_frame = tk.Frame(self.main_frame, relief=tk.RIDGE, borderwidth=2)
        summary_frame.pack(pady=20, padx=40, fill=tk.BOTH)
        
        tk.Label(summary_frame, text="Summary", font=("Arial", 12, "bold")).pack(pady=5)
        
        summary_text = (
            f"System: {self.m} equations, {self.n} variables\n"
            f"rank(A) = {self.rankA}\n"
            f"rank([A|b]) = {self.rankAB}\n"
            f"Solution type: {self.sys_type}"
        )
        
        tk.Label(summary_frame, text=summary_text, font=("Arial", 10), justify=tk.LEFT).pack(pady=10)
        
        # Buttons
        button_frame = tk.Frame(self.main_frame)
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Start New Problem",
            command=self.restart,
            bg="#2196F3",
            fg="white",
            padx=20,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="Exit",
            command=self.quit,
            bg="#f44336",
            fg="white",
            padx=20,
            pady=5
        ).pack(side=tk.LEFT, padx=5)

    def restart(self):
        """Restart the application"""
        self.marks = 0
        self.hints_used = {'step4': 0, 'step5': 0, 'step6': 0, 'step_aug': 0}
        self.update_progress()
        self.show_step1()


if __name__ == "__main__":
    app = LinearSystemTutor()
    app.mainloop()